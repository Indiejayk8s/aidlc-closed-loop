#!/usr/bin/env bash
# One-time AWS setup from your machine (needs AWS CLI v2 signed in to your account).
#   1. Bootstrap stack: GitHub OIDC deploy role, CloudTrail, monthly budget alert
#   2. Prints the role ARN to set as the GitHub variable AWS_DEPLOY_ROLE_ARN
# Usage: scripts/bootstrap-aws.sh <github-username> <budget-email> [monthly-usd]
set -euo pipefail
OWNER="${1:?github username}"; EMAIL="${2:?budget email}"; BUDGET="${3:-20}"
REGION="${AWS_REGION:-us-east-1}"
CREATE_OIDC=true
if grep -q token.actions.githubusercontent.com <<<"$(aws iam list-open-id-connect-providers \
     --query 'OpenIDConnectProviderList[].Arn' --output text)"; then
  CREATE_OIDC=false
  echo "GitHub OIDC provider already exists in this account; reusing it."
fi
aws cloudformation deploy --region "$REGION" \
  --stack-name aidlc-closed-loop-bootstrap \
  --template-file infra/bootstrap/template.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides GitHubOwner="$OWNER" BudgetEmail="$EMAIL" \
      MonthlyBudgetUSD="$BUDGET" CreateOIDCProvider="$CREATE_OIDC" \
  --tags project=aidlc-closed-loop
ROLE=$(aws cloudformation describe-stacks --region "$REGION" --stack-name aidlc-closed-loop-bootstrap \
  --query "Stacks[0].Outputs[?OutputKey=='DeployRoleArn'].OutputValue" --output text)
echo
echo "Deploy role: $ROLE"
echo "Set it in GitHub:  gh variable set AWS_DEPLOY_ROLE_ARN --body '$ROLE'"
