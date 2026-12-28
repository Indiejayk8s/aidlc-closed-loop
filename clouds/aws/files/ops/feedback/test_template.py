"""Checks on the loop's SAM template, read as text so no YAML library is needed."""

import pathlib
import re

TEMPLATE = (pathlib.Path(__file__).resolve().parents[2] / "infra" / "closed-loop" / "template.yaml").read_text()
RULE_NAMES = ["aidlc-closed-loop-alarm-to-issue", "aidlc-closed-loop-finding-to-issue"]


def _block(text, indent, name):
    """The lines nested under `name:` at the given indentation."""
    pad = " " * indent
    match = re.search(rf"^{pad}{name}:\n((?:{pad} .*\n|\s*\n)+)", text, re.MULTILINE)
    assert match, f"{name} is missing from the template"
    return match.group(1)


def _resource(name):
    return _block(TEMPLATE, 2, name)


def test_both_signal_rules_keep_what_they_cannot_deliver():
    function = _resource("FeedbackFunction")
    for event, rule in zip(("AlarmToIssue", "GuardDutyToIssue"), RULE_NAMES):
        block = _block(function, 8, event)
        assert f"RuleName: {rule}\n" in block
        assert re.search(r"DeadLetterConfig:\n\s+Arn: !GetAtt FeedbackDLQ\.Arn\n", block)


def test_finding_severity_is_a_number():
    rule = _block(_resource("FeedbackFunction"), 8, "GuardDutyToIssue")

    assert 'severity: [{ numeric: [">=", 4] }]\n' in rule


def test_queue_policy_admits_those_two_rules_only():
    policy = _resource("FeedbackDLQPolicy")

    assert re.findall(r":rule/(\S+)", policy) == RULE_NAMES
    assert "Principal: { Service: events.amazonaws.com }" in policy
    assert "Action: sqs:SendMessage" in policy
    assert "aws:SourceArn:" in policy and "*" not in policy


def test_function_limits_and_kept_events():
    function = _resource("FeedbackFunction")

    assert re.search(r"^    Timeout: 30$", TEMPLATE, re.MULTILINE)
    assert "MaximumEventAgeInSeconds: 3600\n        MaximumRetryAttempts: 2\n" in function
    assert "DeadLetterQueue:\n        Type: SQS\n        TargetArn: !GetAtt FeedbackDLQ.Arn" in function
    assert "MessageRetentionPeriod: 1209600" in _resource("FeedbackDLQ")


def test_logs_are_kept_30_days():
    logs = _resource("FeedbackLogs")

    assert "LogGroupName: /aidlc-closed-loop/feedback\n" in logs
    assert "RetentionInDays: 30\n" in logs
    assert "LogGroup: !Ref FeedbackLogs" in _resource("FeedbackFunction")


def test_alert_email_is_asked_for_and_has_no_default():
    email = _block(TEMPLATE, 2, "AlertEmail")

    assert "Default" not in email
    subscription = _resource("AlertSubscription")
    assert "Protocol: email" in subscription and "Endpoint: !Ref AlertEmail" in subscription
    assert "TopicArn: !Ref AlertTopic" in subscription


def test_loop_alarms_email_and_cannot_feed_the_loop():
    for resource, name in (("FeedbackErrorsAlarm", "closed-loop-feedback-errors"),
                           ("FeedbackQueueAlarm", "closed-loop-feedback-dlq")):
        alarm = _resource(resource)
        assert f"AlarmName: {name}\n" in alarm
        assert not name.startswith("aidlc-closed-loop-")
        assert "AlarmActions: [!Ref AlertTopic]" in alarm
        assert "Threshold: 1\n" in alarm and "Period: 300\n" in alarm


def test_queue_alarm_watches_waiting_signals():
    alarm = _resource("FeedbackQueueAlarm")

    assert "Namespace: AWS/SQS\n" in alarm
    assert "MetricName: ApproximateNumberOfMessagesVisible\n" in alarm
    assert "Value: !GetAtt FeedbackDLQ.QueueName" in alarm
    assert "Statistic: Maximum\n" in alarm
    assert "TreatMissingData: notBreaching" in alarm


def test_unencrypted_topic_records_its_reason():
    assert re.search(r"- id: CKV_AWS_26\n\s+comment: \S+", _resource("AlertTopic"))
