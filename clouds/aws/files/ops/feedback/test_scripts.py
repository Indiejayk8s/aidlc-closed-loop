"""Runs the loop's shell scripts against stand-in `aws`, `sam` and `gh` programs."""

import json
import os
import pathlib
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

import handler

SCRIPTS = pathlib.Path(__file__).resolve().parents[2] / "scripts"
FIREWALL = "aidlc-closed-loop-waf-blocked-spike"
PRODUCTION = ["aidlc-closed-loop-api-5xx-production", "aidlc-closed-loop-bedrock-throttles-production"]
NOT_FIRED = ["aidlc-closed-loop-api-5xx-staging", "aidlc-closed-loop-loop-test"]
NEW, OLD = "2999-01-01T00:00:00Z", "2000-01-01T00:00:00Z"

# Records every call, then answers from the test's configuration. For `gh`, the script's own
# --jq filter is run by the real jq over the configured issues or comments.
STAND_IN = """#!{python}
import json, os, subprocess, sys

tool, args = os.path.basename(sys.argv[0]), sys.argv[1:]
with open(os.environ["STUB_LOG"], "a") as log:
    log.write(json.dumps([tool, *args]) + "\\n")
with open(os.environ["STUB_CONFIG"]) as handle:
    config = json.load(handle)
line = " ".join([tool, *args])
if any(fragment in line for fragment in config.get("fail", [])):
    sys.exit("AccessDenied")
if tool == "gh":
    path = next(a for a in args if a.startswith("repos/"))
    if "/comments" in path:
        payload = config.get("comments", {{}}).get(path.split("/")[4], [])
    else:
        payload = config.get("issues", [])
    jq = args[args.index("--jq") + 1]
    sys.exit(subprocess.run(["jq", "-r", jq], input=json.dumps(payload), text=True).returncode)
for fragment, output in config.get("output", {{}}).items():
    if fragment in line:
        print(output)
        break
"""


@pytest.fixture
def run(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for tool in ("aws", "sam", "gh"):
        stub = bin_dir / tool
        stub.write_text(STAND_IN.format(python=sys.executable))
        stub.chmod(0o755)
    log = tmp_path / "calls.log"

    def _run(script, *args, config=None, env=None):
        log.write_text("")
        (tmp_path / "config.json").write_text(json.dumps(config or {}))
        # Built from nothing, so no real credentials or settings reach a script.
        environment = {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(tmp_path),
            "STUB_LOG": str(log),
            "STUB_CONFIG": str(tmp_path / "config.json"),
            "CHECK_TIMEOUT": "0",
            "CHECK_INTERVAL": "0",
            **(env or {}),
        }
        result = subprocess.run(["/bin/bash", str(SCRIPTS / script), *args], env=environment,
                                capture_output=True, text=True, timeout=60)
        result.calls = [json.loads(line) for line in log.read_text().splitlines()]
        return result

    return _run


def _option(call, name):
    return call[call.index(name) + 1]


def _calls(result, *start):
    return [call for call in result.calls if call[: len(start)] == list(start)]


# --------------------------------------------------------------------------- deploy
def test_deploy_needs_the_alert_address(run):
    result = run("deploy-closed-loop.sh", "me")

    assert result.returncode != 0
    assert "ALERT_EMAIL" in result.stderr
    assert result.calls == []


def test_deploy_passes_the_alert_address_to_the_stack(run):
    result = run("deploy-closed-loop.sh", "me", env={"ALERT_EMAIL": "operator@example.com"})

    assert result.returncode == 0, result.stderr
    deploy = _calls(result, "sam", "deploy")[0]
    assert "AlertEmail=operator@example.com" in deploy
    assert "GitHubRepo=me/aidlc-closed-loop" in deploy


# --------------------------------------------------------------------------- firewall alarm
def _waf_config(**extra):
    return {"output": {"get-caller-identity": "123456789012", "put-targets": "0"}, **extra}


def test_firewall_alarm_is_created_and_forwarded(run):
    result = run("create-waf-alarm.sh", config=_waf_config(fail=["get-role"]))

    assert result.returncode == 0, result.stderr
    alarm = _calls(result, "aws", "cloudwatch", "put-metric-alarm")[0]
    assert _option(alarm, "--region") == "us-east-1"
    assert _option(alarm, "--alarm-name") == FIREWALL
    assert _option(alarm, "--namespace") == "AWS/WAFV2"
    assert _option(alarm, "--metric-name") == "BlockedRequests"
    assert "Name=WebACL,Value=aidlc-closed-loop-web" in alarm and "Name=Rule,Value=ALL" in alarm
    assert (_option(alarm, "--statistic"), _option(alarm, "--threshold")) == ("Sum", "100")
    assert (_option(alarm, "--period"), _option(alarm, "--evaluation-periods")) == ("300", "1")
    assert _option(alarm, "--treat-missing-data") == "notBreaching"

    bus = "arn:aws:events:us-east-2:123456789012:event-bus/default"
    assert len(_calls(result, "aws", "iam", "create-role")) == 1
    policy = json.loads(_option(_calls(result, "aws", "iam", "put-role-policy")[0], "--policy-document"))
    assert policy["Statement"] == [{"Effect": "Allow", "Action": "events:PutEvents", "Resource": bus}]

    rule = _calls(result, "aws", "events", "put-rule")[0]
    assert _option(rule, "--region") == "us-east-1"
    pattern = json.loads(_option(rule, "--event-pattern"))
    assert pattern["detail"] == {"alarmName": [FIREWALL], "state": {"value": ["ALARM"]}}
    target = _option(_calls(result, "aws", "events", "put-targets")[0], "--targets")
    assert f"Arn={bus}," in target
    assert target.endswith("RoleArn=arn:aws:iam::123456789012:role/aidlc-closed-loop-forward-waf")


def test_firewall_setup_run_again_updates_the_role(run):
    result = run("create-waf-alarm.sh", config=_waf_config())

    assert result.returncode == 0, result.stderr
    assert _calls(result, "aws", "iam", "create-role") == []
    assert len(_calls(result, "aws", "iam", "update-assume-role-policy")) == 1


def test_firewall_setup_stops_when_refused(run):
    result = run("create-waf-alarm.sh", config=_waf_config(fail=["put-metric-alarm"]))

    assert result.returncode != 0
    assert "Stop and ask" in result.stderr
    assert _calls(result, "aws", "iam") == [] and _calls(result, "aws", "events") == []


def test_firewall_setup_stops_when_the_target_is_rejected(run):
    config = {"output": {"get-caller-identity": "123456789012", "put-targets": "1"}}

    result = run("create-waf-alarm.sh", config=config)

    assert result.returncode != 0
    assert "Stop and ask" in result.stderr


# --------------------------------------------------------------------------- check run
def _issue(number, name, created=NEW, author="me"):
    fingerprint = handler.fingerprint_hash(f"cloudwatch:{name}")
    return {"number": number, "created_at": created, "user": {"login": author},
            "body": f"x <!-- {handler.FINGERPRINT_MARKER}{fingerprint} -->"}


def _check_config(issues, **extra):
    listed = "\t".join([*PRODUCTION, *NOT_FIRED])
    return {"output": {"describe-alarms": listed}, "issues": issues, **extra}


def _fired(result, state):
    return [(_option(c, "--alarm-name"), _option(c, "--region"))
            for c in _calls(result, "aws", "cloudwatch", "set-alarm-state")
            if _option(c, "--state-value") == state]


def test_check_fires_every_production_alarm_and_finds_its_issue(run):
    issues = [_issue(n, name) for n, name in enumerate([*PRODUCTION, FIREWALL], start=1)]

    result = run("check-alarms.sh", "me", config=_check_config(issues))

    assert result.returncode == 0, result.stderr
    expected = [(name, "us-east-2") for name in PRODUCTION] + [(FIREWALL, "us-east-1")]
    assert _fired(result, "OK") == expected and _fired(result, "ALARM") == expected
    states = [_option(c, "--state-value") for c in _calls(result, "aws", "cloudwatch", "set-alarm-state")]
    assert states == ["OK", "ALARM"] * 3
    for number, name in enumerate([*PRODUCTION, FIREWALL], start=1):
        assert f"OK {name}: issue #{number}" in result.stdout


def test_check_counts_an_older_issue_only_when_the_loop_commented_since(run):
    api, throttles = PRODUCTION
    config = _check_config(
        [_issue(1, api, created=OLD), _issue(2, throttles, created=OLD), _issue(3, FIREWALL)],
        comments={
            "1": [{"id": 11, "user": {"login": "me"}, "body": "Seen again.", "created_at": NEW}],
            "2": [
                {"id": 21, "user": {"login": "me"}, "body": "Seen again.", "created_at": OLD},
                {"id": 22, "user": {"login": "outsider"}, "body": "Seen again.", "created_at": NEW},
                {"id": 23, "user": {"login": "me"}, "body": "Looking into it.", "created_at": NEW},
            ],
        },
    )

    result = run("check-alarms.sh", "me", config=config)

    assert result.returncode == 1
    assert f"OK {api}: issue #1" in result.stdout
    assert result.stderr.split("Alarms without an issue:\n")[1].split() == [throttles]


def test_check_allows_for_a_machine_clock_ahead_of_github(run):
    """An issue stamped 30 seconds before this machine's firing time still counts."""
    stamped = (datetime.now(timezone.utc) - timedelta(seconds=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    issues = [_issue(n, name, created=stamped) for n, name in enumerate([*PRODUCTION, FIREWALL], start=1)]

    result = run("check-alarms.sh", "me", config=_check_config(issues))

    assert result.returncode == 0, result.stderr


def test_check_names_each_alarm_without_an_owner_issue(run):
    api, throttles = PRODUCTION
    issues = [_issue(1, api, author="outsider"), _issue(2, throttles)]

    result = run("check-alarms.sh", "me", config=_check_config(issues))

    assert result.returncode == 1
    assert result.stderr.split("Alarms without an issue:\n")[1].split() == [api, FIREWALL]


def test_check_names_an_alarm_it_could_not_fire(run):
    issues = [_issue(n, name) for n, name in enumerate(PRODUCTION, start=1)]
    config = _check_config(issues, fail=["set-alarm-state --region us-east-1"])

    result = run("check-alarms.sh", "me", config=config)

    assert result.returncode == 1
    assert f"Could not fire {FIREWALL}" in result.stderr
    assert result.stderr.split("Alarms without an issue:\n")[1].split() == [FIREWALL]


def test_check_fails_when_no_production_alarm_exists(run):
    config = {"output": {"describe-alarms": "\t".join(NOT_FIRED)}}

    result = run("check-alarms.sh", "me", config=config)

    assert result.returncode != 0
    assert "No production alarm" in result.stderr
    assert _calls(result, "aws", "cloudwatch", "set-alarm-state") == []


def test_check_fires_nothing_when_github_cannot_be_read(run):
    result = run("check-alarms.sh", "me", config=_check_config([], fail=["gh api"]))

    assert result.returncode != 0
    assert _calls(result, "aws") == []
