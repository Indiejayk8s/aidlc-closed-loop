"""Unit tests for the closed-loop feedback Lambda (no AWS or GitHub calls)."""

import os

import pytest

import handler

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
            return [{"number": 3, "body": f"x <!-- {handler.FINGERPRINT_MARKER}{fp} -->"}]
        return {}

    monkeypatch.setattr(handler, "github", fake)
    assert handler.lambda_handler(ALARM_EVENT) == {"action": "commented", "issue": 3}
    assert calls[-1] == ("POST", "/repos/me/aidlc-closed-loop/issues/3/comments")
