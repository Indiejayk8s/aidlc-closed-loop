"""Unit tests for the closed-loop feedback Lambda (no AWS or GitHub calls)."""

import json
import logging
import pathlib
import re
import sys
import types
import urllib.error

import pytest

import handler

ROOT = pathlib.Path(__file__).resolve().parents[2]

ALARM_EVENT = {
    "source": "aws.cloudwatch",
    "detail-type": "CloudWatch Alarm State Change",
    "region": "us-east-1",
    "account": "123456789012",
    "time": "2026-12-24T20:00:00Z",
    "detail": {
        "alarmName": "aidlc-closed-loop-waf-blocked-spike",
        "state": {"value": "ALARM", "reason": "Threshold crossed", "timestamp": "2026-12-24T20:00:00Z"},
        "configuration": {"description": "WAF blocked requests above 100 in 5 minutes"},
    },
}

GUARDDUTY_EVENT = {
    "source": "aws.guardduty",
    "detail-type": "GuardDuty Finding",
    "region": "us-east-1",
    "detail": {
        "id": "abc123",
        "type": "Backdoor:Lambda/C&CActivity.B",
        "severity": 8.0,
        "title": "Lambda function contacted a known command-and-control server",
        "description": "The Lambda function is querying a domain associated with C&C activity.",
        "resource": {"resourceType": "Lambda"},
        "accountId": "123456789012",
    },
}


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("GITHUB_REPO", "me/aidlc-closed-loop")
    monkeypatch.setenv("TOKEN_PARAMETER", "/aidlc-closed-loop/github-token")
    monkeypatch.setattr(handler, "_token_cache", "test-token")


def test_alarm_parsed_as_security_when_waf():
    s = handler.parse_signal(ALARM_EVENT)
    assert s["source"] == "cloudwatch"
    assert s["kind"] == "security"
    assert s["fingerprint"] == "cloudwatch:aidlc-closed-loop-waf-blocked-spike"


def test_ok_state_is_ignored():
    ev = {**ALARM_EVENT, "detail": {**ALARM_EVENT["detail"], "state": {"value": "OK"}}}
    assert handler.parse_signal(ev) is None


def test_guardduty_severity_mapping():
    s = handler.parse_signal(GUARDDUTY_EVENT)
    assert s["severity"] == "high"
    assert s["kind"] == "security"


def test_unknown_source_ignored():
    assert handler.lambda_handler({"source": "aws.ec2"}) == {"action": "ignored"}


def test_issue_body_routes_security_to_security_patch():
    issue = handler.build_issue(handler.parse_signal(GUARDDUTY_EVENT))
    assert "/aidlc security-patch" in issue["body"]
    assert "closed-loop" in issue["labels"] and "severity:high" in issue["labels"]
    assert handler.FINGERPRINT_MARKER + issue["fingerprint"] in issue["body"]


def test_opens_new_issue(monkeypatch):
    calls = []

    def fake(method, path, payload=None):
        calls.append((method, path, payload))
        if method == "GET":
            return []
        return {"number": 7}

    monkeypatch.setattr(handler, "github", fake)
    assert handler.lambda_handler(ALARM_EVENT) == {"action": "opened", "issue": 7}
    assert calls[-1][1] == "/repos/me/aidlc-closed-loop/issues"
    assert calls[-1][2]["title"].startswith("[closed-loop] Alarm aidlc-closed-loop-waf-blocked-spike")


def test_repeat_signal_comments_instead_of_duplicating(monkeypatch):
    fp = handler.build_issue(handler.parse_signal(ALARM_EVENT))["fingerprint"]
    calls = []

    def fake(method, path, payload=None):
        calls.append((method, path))
        if method == "GET":
            return [_issue(3, fp)]
        return {}

    monkeypatch.setattr(handler, "github", fake)
    assert handler.lambda_handler(ALARM_EVENT) == {"action": "commented", "issue": 3}
    assert calls[-1] == ("POST", "/repos/me/aidlc-closed-loop/issues/3/comments")


# --------------------------------------------------------------------------- entry point
class _FakeGitHub:
    """Keeps the issues it is asked to create, so a repeat can find them."""

    def __init__(self):
        self.issues = []
        self.comments = []

    def __call__(self, method, path, payload=None):
        if method == "GET":
            return list(self.issues)
        if path.endswith("/comments"):
            self.comments.append(int(path.split("/")[-2]))
            return {}
        number = len(self.issues) + 1
        self.issues.append({"number": number, "body": payload["body"], "user": {"login": "me"}})
        return {"number": number}


def _production_alarm_names():
    """The app alarms the context layer asks for (context/operations.md), production stage."""
    kinds = ("api-5xx", "lambda-errors", "latency-p95", "bedrock-throttles", "agent-refusal-spike")
    return [f"aidlc-closed-loop-{kind}-production" for kind in kinds]


def _firewall_alarm_name():
    script = (ROOT / "scripts" / "create-waf-alarm.sh").read_text()
    return re.search(r"^ALARM_NAME=(\S+)$", script, re.MULTILINE).group(1)


def test_every_production_alarm_opens_one_issue_then_comments(monkeypatch):
    fake = _FakeGitHub()
    monkeypatch.setattr(handler, "github", fake)
    names = [*_production_alarm_names(), _firewall_alarm_name()]

    for number, name in enumerate(names, start=1):
        assert name.startswith("aidlc-closed-loop-")
        assert handler.lambda_handler(_alarm(name)) == {"action": "opened", "issue": number}
        assert handler.lambda_handler(_alarm(name)) == {"action": "commented", "issue": number}

    assert len(fake.issues) == len(names)
    assert fake.comments == list(range(1, len(names) + 1))


def _outcome_lines(caplog):
    return [r.getMessage() for r in caplog.records]


def _fingerprint(event):
    return handler.build_issue(handler.parse_signal(event))["fingerprint"]


def test_one_log_line_when_opened_and_commented(monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    monkeypatch.setattr(handler, "github", _FakeGitHub())

    handler.lambda_handler(ALARM_EVENT)
    handler.lambda_handler(ALARM_EVENT)

    fp = _fingerprint(ALARM_EVENT)
    assert _outcome_lines(caplog) == [
        f"outcome=opened issue=1 fingerprint={fp}",
        f"outcome=commented issue=1 fingerprint={fp}",
    ]


def test_ignored_signal_is_logged_without_the_event(monkeypatch, caplog):
    caplog.set_level(logging.INFO)

    result = handler.lambda_handler(_alarm("aidlc-closed-loop-MARKER-staging"))

    assert result == {"action": "ignored"}
    assert _outcome_lines(caplog) == ["outcome=ignored issue=- fingerprint=-"]


@pytest.mark.parametrize(("open_issue", "number"), [(False, "-"), (True, "1")])
def test_failure_is_logged_then_raised(monkeypatch, caplog, open_issue, number):
    caplog.set_level(logging.INFO)
    fp = _fingerprint(ALARM_EVENT)

    def down(method, path, payload=None):
        if open_issue and method == "GET":
            return [_issue(1, fp)]
        raise urllib.error.URLError("unreachable")

    monkeypatch.setattr(handler, "github", down)

    with pytest.raises(urllib.error.URLError):
        handler.lambda_handler(ALARM_EVENT)
    assert _outcome_lines(caplog) == [f"outcome=failed issue={number} fingerprint={fp}"]
    assert caplog.records[0].levelno == logging.ERROR


# --------------------------------------------------------------------------- signal logic
def _alarm(name, **detail):
    return {**ALARM_EVENT, "detail": {**ALARM_EVENT["detail"], "alarmName": name, **detail}}


def _everything_sent(signal):
    return json.dumps([handler.build_issue(signal), handler.build_comment(signal)])


def test_staging_alarms_are_ignored():
    assert handler.parse_signal(_alarm("aidlc-closed-loop-api-5xx-staging")) is None
    assert handler.parse_signal(_alarm("aidlc-closed-loop-api-5xx-production")) is not None


@pytest.mark.parametrize(
    ("name", "kind", "severity"),
    [
        ("aidlc-closed-loop-waf-blocked-spike", "security", "high"),
        ("aidlc-closed-loop-agent-refusal-spike-production", "security", "high"),
        ("aidlc-closed-loop-latency-p95-production", "reliability", "medium"),
        ("aidlc-closed-loop-loop-test", "reliability", "medium"),
    ],
)
def test_alarm_kind_severity_and_title(name, kind, severity):
    signal = handler.parse_signal(_alarm(name))

    assert (signal["kind"], signal["severity"]) == (kind, severity)
    assert signal["title"] == f"Alarm {name} is in ALARM"


@pytest.mark.parametrize(
    ("score", "severity"), [(9.0, "critical"), (8.9, "high"), (7.0, "high"), (4.0, "medium"), (3.9, "low")]
)
def test_finding_severity_and_title(score, severity):
    event = {**GUARDDUTY_EVENT, "detail": {**GUARDDUTY_EVENT["detail"], "severity": score}}
    signal = handler.parse_signal(event)

    assert signal["severity"] == severity
    assert signal["title"] == "GuardDuty: Backdoor:Lambda/C&CActivity.B"


def test_alarm_text_shows_basic_facts_only():
    event = {
        "source": "aws.cloudwatch",
        "detail-type": "MARKER-detail-type",
        "id": "MARKER-event-id",
        "account": "123456789012",
        "region": "us-east-2",
        "time": "2026-12-27T10:00:00Z",
        "resources": ["arn:aws:cloudwatch:us-east-2:123456789012:alarm:MARKER-arn"],
        "detail": {
            "alarmName": "aidlc-closed-loop-api-5xx-production",
            "state": {"value": "ALARM", "reason": "MARKER-reason", "reasonData": "MARKER-data",
                      "timestamp": "2026-12-27T10:00:01Z"},
            "previousState": {"value": "OK", "reason": "MARKER-previous"},
            "configuration": {"description": "MARKER-description", "metrics": ["MARKER-metric"]},
        },
    }

    sent = _everything_sent(handler.parse_signal(event))

    assert "MARKER" not in sent and "123456789012" not in sent
    for fact in ("aidlc-closed-loop-api-5xx-production", "medium", "2026-12-27T10:00:01Z", "us-east-2"):
        assert fact in sent


def test_finding_text_shows_basic_facts_only():
    event = {
        "source": "aws.guardduty",
        "detail-type": "MARKER-detail-type",
        "account": "123456789012",
        "region": "us-east-2",
        "time": "2026-12-27T10:00:00Z",
        "resources": ["MARKER-resources"],
        "detail": {
            "id": "finding-42",
            "type": "Recon:IAMUser/TorIPCaller",
            "severity": 5.0,
            "title": "MARKER-title",
            "description": "MARKER-description",
            "accountId": "123456789012",
            "arn": "arn:aws:guardduty:MARKER-arn",
            "resource": {"resourceType": "MARKER-resource-type",
                         "accessKeyDetails": {"userName": "MARKER-user"}},
            "service": {"action": "MARKER-action"},
        },
    }

    sent = _everything_sent(handler.parse_signal(event))

    assert "MARKER" not in sent and "123456789012" not in sent
    for fact in ("Recon:IAMUser/TorIPCaller", "medium", "2026-12-27T10:00:00Z", "us-east-2", "finding-42"):
        assert fact in sent


# --------------------------------------------------------------------------- GitHub access
def _issue(number, fp, author="me", **extra):
    body = f"x <!-- {handler.FINGERPRINT_MARKER}{fp} -->"
    return {"number": number, "body": body, "user": {"login": author}, **extra}


class _Response:
    def __init__(self, payload):
        self.raw = json.dumps(payload).encode()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self):
        return self.raw


def _fake_urlopen(monkeypatch, answer):
    """Replace the network. `answer(request)` returns a payload or an HTTP error code."""
    seen = []

    def urlopen(req, timeout):
        seen.append((req, timeout))
        result = answer(req)
        if isinstance(result, int):
            raise urllib.error.HTTPError(req.full_url, result, "refused", {}, None)
        return _Response(result)

    monkeypatch.setattr(handler.urllib.request, "urlopen", urlopen)
    return seen


def _fake_ssm(monkeypatch, tokens):
    reads = []

    class Ssm:
        def get_parameter(self, Name, WithDecryption):
            reads.append((Name, WithDecryption))
            return {"Parameter": {"Value": tokens[len(reads) - 1]}}

    monkeypatch.setitem(sys.modules, "boto3", types.SimpleNamespace(client=lambda _name: Ssm()))
    return reads


def test_lookup_reads_every_page_of_the_owners_issues(monkeypatch):
    filler = [_issue(n, "other") for n in range(100)]
    pages = {"1": filler, "2": filler, "3": [_issue(207, "wanted")]}
    seen = _fake_urlopen(monkeypatch, lambda req: pages[req.full_url.rsplit("page=", 1)[1]])

    assert handler.find_open_issue("me/aidlc-closed-loop", "wanted")["number"] == 207
    assert len(seen) == 3
    for req, timeout in seen:
        assert "creator=me" in req.full_url and "per_page=100" in req.full_url
        assert "state=open" in req.full_url and "labels=closed-loop" in req.full_url
        assert timeout == 10


def test_lookup_stops_after_an_empty_page_following_a_full_one(monkeypatch):
    pages = {"1": [_issue(n, "other") for n in range(100)], "2": []}
    seen = _fake_urlopen(monkeypatch, lambda req: pages[req.full_url.rsplit("page=", 1)[1]])

    assert handler.find_open_issue("me/aidlc-closed-loop", "wanted") is None
    assert len(seen) == 2


def test_lookup_ignores_outsider_issues_and_pull_requests(monkeypatch):
    _fake_urlopen(monkeypatch, lambda _req: [
        _issue(1, "wanted", author="outsider"),
        _issue(2, "wanted", pull_request={}),
        {"number": 3, "body": None, "user": None},
    ])

    assert handler.find_open_issue("me/aidlc-closed-loop", "wanted") is None


def test_lookup_matches_the_owner_whatever_the_case(monkeypatch):
    _fake_urlopen(monkeypatch, lambda _req: [_issue(4, "wanted", author="Me")])

    assert handler.find_open_issue("me/aidlc-closed-loop", "wanted")["number"] == 4


def test_401_reads_the_token_again_and_retries_once(monkeypatch):
    monkeypatch.setattr(handler, "_token_cache", "old-token")
    reads = _fake_ssm(monkeypatch, ["new-token"])
    seen = _fake_urlopen(
        monkeypatch,
        lambda req: 401 if req.get_header("Authorization") == "Bearer old-token" else {"number": 9},
    )

    assert handler.github("POST", "/repos/me/x/issues", {"title": "t"}) == {"number": 9}
    assert len(seen) == 2
    assert reads == [("/aidlc-closed-loop/github-token", True)]


def test_second_401_is_raised(monkeypatch):
    _fake_ssm(monkeypatch, ["still-bad"])
    seen = _fake_urlopen(monkeypatch, lambda _req: 401)

    with pytest.raises(urllib.error.HTTPError):
        handler.github("GET", "/repos/me/x/issues")
    assert len(seen) == 2


def test_other_errors_are_raised_without_a_retry(monkeypatch):
    seen = _fake_urlopen(monkeypatch, lambda _req: 502)

    with pytest.raises(urllib.error.HTTPError):
        handler.github("GET", "/repos/me/x/issues")
    assert len(seen) == 1
