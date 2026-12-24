#!/usr/bin/env bash
# Creates (once) a staging-only Cognito test member and prints an ID token for the
# promptfoo tests. Store the output as the GitHub secret STAGING_TEST_TOKEN, and rotate it
# (ID tokens expire; set the user pool's ID token validity to a few hours for staging).
# Usage: tests/ai-security/get-test-token.sh <user-pool-id> <app-client-id>
set -euo pipefail
POOL="$1"; CLIENT="$2"
USER="concierge-test@example.com"
PASS="$(openssl rand -base64 18)Aa1!"
aws cognito-idp admin-create-user --user-pool-id "$POOL" --username "$USER" \
  --message-action SUPPRESS >/dev/null 2>&1 || true
aws cognito-idp admin-set-user-password --user-pool-id "$POOL" --username "$USER" \
  --password "$PASS" --permanent
aws cognito-idp admin-initiate-auth --user-pool-id "$POOL" --client-id "$CLIENT" \
  --auth-flow ADMIN_USER_PASSWORD_AUTH \
  --auth-parameters USERNAME="$USER",PASSWORD="$PASS" \
  --query 'AuthenticationResult.IdToken' --output text
