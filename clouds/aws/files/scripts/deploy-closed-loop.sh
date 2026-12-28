#!/usr/bin/env bash
# Deploys the closed-loop stack (EventBridge rules + feedback Lambda) from your machine.
# First store a fine-grained GitHub token (Repository access: only aidlc-closed-loop;
# Permissions: Issues read and write) in SSM Parameter Store:
#   read -rs GH_TOKEN && aws ssm put-parameter --name /aidlc-closed-loop/github-token \
#     --type SecureString --value "$GH_TOKEN" --overwrite && unset GH_TOKEN
# Usage: ALERT_EMAIL=<address> scripts/deploy-closed-loop.sh <github-username> [enable-guardduty:true|false]
# ALERT_EMAIL is emailed when the loop itself fails. Confirm the subscription email once.
set -euo pipefail
OWNER="${1:?github username}"; GUARDDUTY="${2:-false}"
: "${ALERT_EMAIL:?set ALERT_EMAIL to the address emailed when the loop itself fails}"
REGION="${AWS_REGION:-us-east-2}"
sam build --template-file infra/closed-loop/template.yaml
sam deploy --region "$REGION" --stack-name aidlc-closed-loop-feedback --resolve-s3 \
  --capabilities CAPABILITY_IAM --no-confirm-changeset --no-fail-on-empty-changeset \
  --parameter-overrides GitHubRepo="$OWNER/aidlc-closed-loop" EnableGuardDuty="$GUARDDUTY" AlertEmail="$ALERT_EMAIL" \
  --tags project=aidlc-closed-loop
echo
echo "Prove the loop: an issue labeled closed-loop should appear within a minute:"
echo "  aws cloudwatch set-alarm-state --alarm-name aidlc-closed-loop-loop-test --state-value ALARM --state-reason 'closed-loop smoke test'"
