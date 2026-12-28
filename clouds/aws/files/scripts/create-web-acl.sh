#!/usr/bin/env bash
# Creates the one CloudFront web ACL that staging and production share, in
# us-east-1 and directly through WAF, then stores its ARN in us-east-2 for the app template.
# Run once from your machine, before the first app deploy. Running it again reuses the ACL.
# Usage: scripts/create-web-acl.sh
set -euo pipefail

NAME=aidlc-closed-loop-web
WAF_REGION=us-east-1
APP_REGION="${AWS_REGION:-us-east-2}"
PARAMETER=/aidlc-closed-loop/web-acl-arn
RATE_LIMIT=5000 # requests per address in 5 minutes

visibility() {
  printf '{"SampledRequestsEnabled":true,"CloudWatchMetricsEnabled":true,"MetricName":"%s"}' "$1"
}

managed_rule() {
  printf '{"Name":"%s","Priority":%d,"OverrideAction":{"None":{}},"Statement":{"ManagedRuleGroupStatement":{"VendorName":"AWS","Name":"%s"}},"VisibilityConfig":%s}' \
    "$1" "$2" "$1" "$(visibility "$1")"
}

RATE_RULE=$(printf '{"Name":"rate-limit","Priority":3,"Action":{"Block":{}},"Statement":{"RateBasedStatement":{"Limit":%d,"EvaluationWindowSec":300,"AggregateKeyType":"IP"}},"VisibilityConfig":%s}' \
  "$RATE_LIMIT" "$(visibility rate-limit)")

RULES="[$(managed_rule AWSManagedRulesCommonRuleSet 0),$(managed_rule AWSManagedRulesKnownBadInputsRuleSet 1),$(managed_rule AWSManagedRulesAmazonIpReputationList 2),$RATE_RULE]"

ARN=$(aws wafv2 list-web-acls --scope CLOUDFRONT --region "$WAF_REGION" \
  --query "WebACLs[?Name=='$NAME'].ARN | [0]" --output text)

if [ "$ARN" = "None" ] || [ -z "$ARN" ]; then
  if ! ARN=$(aws wafv2 create-web-acl --scope CLOUDFRONT --region "$WAF_REGION" \
    --name "$NAME" \
    --description "aidlc-closed-loop CloudFront web ACL, shared by staging and production" \
    --default-action '{"Allow":{}}' \
    --rules "$RULES" \
    --visibility-config "$(visibility "$NAME")" \
    --tags Key=project,Value=aidlc-closed-loop \
    --query Summary.ARN --output text); then
    echo "AWS refused to create the web ACL. Stop and ask before going on." >&2
    exit 1
  fi
  echo "Created web ACL $NAME."
else
  echo "Web ACL $NAME already exists; reusing it."
fi

aws ssm put-parameter --region "$APP_REGION" --name "$PARAMETER" \
  --type String --value "$ARN" --overwrite >/dev/null
echo "Stored its ARN in $PARAMETER ($APP_REGION)."
