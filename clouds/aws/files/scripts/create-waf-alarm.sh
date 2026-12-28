#!/usr/bin/env bash
# Creates the firewall alarm in us-east-1, where the shared CloudFront web ACL publishes its
# numbers, and forwards its ALARM events to the closed loop in us-east-2. Run once from
# your machine, after the closed-loop stack and the app are deployed. Running it again changes
# nothing. If AWS refuses any step, it stops: ask before going on.
# Usage: scripts/create-waf-alarm.sh
set -euo pipefail

ALARM_NAME=aidlc-closed-loop-waf-blocked-spike
WEB_ACL=aidlc-closed-loop-web
ROLE_NAME=aidlc-closed-loop-forward-waf
RULE_NAME=aidlc-closed-loop-forward-waf
WAF_REGION=us-east-1
APP_REGION="${AWS_REGION:-us-east-2}"

refused() {
  echo "AWS refused to $1. Stop and ask before going on." >&2
  exit 1
}

ACCOUNT=$(aws sts get-caller-identity --query Account --output text) || refused "say who you are"
BUS_ARN="arn:aws:events:$APP_REGION:$ACCOUNT:event-bus/default"
ROLE_ARN="arn:aws:iam::$ACCOUNT:role/$ROLE_NAME"

# 100 or more requests blocked by all rules together in 5 minutes. No data is not a breach.
aws cloudwatch put-metric-alarm --region "$WAF_REGION" \
  --alarm-name "$ALARM_NAME" \
  --alarm-description "The shared web ACL blocked 100 or more requests in 5 minutes." \
  --namespace AWS/WAFV2 --metric-name BlockedRequests \
  --dimensions "Name=WebACL,Value=$WEB_ACL" Name=Rule,Value=ALL \
  --statistic Sum --period 300 --evaluation-periods 1 --threshold 100 \
  --comparison-operator GreaterThanOrEqualToThreshold --treat-missing-data notBreaching ||
  refused "create the alarm $ALARM_NAME in $WAF_REGION"

TRUST='{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"events.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
if aws iam get-role --role-name "$ROLE_NAME" >/dev/null 2>&1; then
  aws iam update-assume-role-policy --role-name "$ROLE_NAME" --policy-document "$TRUST" ||
    refused "update the role $ROLE_NAME"
else
  aws iam create-role --role-name "$ROLE_NAME" --assume-role-policy-document "$TRUST" \
    --tags Key=project,Value=aidlc-closed-loop >/dev/null || refused "create the role $ROLE_NAME"
fi

# The role may only put events on the us-east-2 default bus.
aws iam put-role-policy --role-name "$ROLE_NAME" --policy-name put-events \
  --policy-document "$(printf '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"events:PutEvents","Resource":"%s"}]}' "$BUS_ARN")" ||
  refused "set what the role $ROLE_NAME may do"

aws events put-rule --region "$WAF_REGION" --name "$RULE_NAME" --state ENABLED \
  --description "Forwards the firewall alarm to the closed loop in $APP_REGION." \
  --event-pattern "$(printf '{"source":["aws.cloudwatch"],"detail-type":["CloudWatch Alarm State Change"],"detail":{"alarmName":["%s"],"state":{"value":["ALARM"]}}}' "$ALARM_NAME")" \
  >/dev/null || refused "create the rule $RULE_NAME in $WAF_REGION"

# put-targets succeeds even when it rejects a target, so its count is checked too.
FAILED=$(aws events put-targets --region "$WAF_REGION" --rule "$RULE_NAME" \
  --targets "Id=default-bus,Arn=$BUS_ARN,RoleArn=$ROLE_ARN" \
  --query FailedEntryCount --output text) || refused "point the rule $RULE_NAME at $APP_REGION"
[ "$FAILED" = "0" ] || refused "point the rule $RULE_NAME at $APP_REGION"

echo "The firewall alarm $ALARM_NAME is set up and forwards to $APP_REGION."
echo "Prove it with scripts/check-alarms.sh <github-username>."
