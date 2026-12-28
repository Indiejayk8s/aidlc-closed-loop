#!/usr/bin/env bash
# Proves that every production alarm opens a GitHub issue. It fires each alarm ending
# -production in us-east-2 and the firewall alarm in us-east-1, then waits up to 5 minutes for
# the repository owner's issue with that alarm's fingerprint, opened or commented on after the
# firing. It names each alarm without one and ends with an error. Close the test issues
# afterwards. Run it from your machine, never in the pipeline.
# Usage: scripts/check-alarms.sh <github-username>
set -euo pipefail

OWNER="${1:?github username}"
if ! [[ "$OWNER" =~ ^[A-Za-z0-9-]+$ ]]; then
  echo "Not a GitHub username: $OWNER" >&2
  exit 1
fi
OWNER_LC=$(printf '%s' "$OWNER" | tr '[:upper:]' '[:lower:]')
REPO="$OWNER/aidlc-closed-loop"
APP_REGION="${AWS_REGION:-us-east-2}"
WAF_REGION=us-east-1
FIREWALL_ALARM=aidlc-closed-loop-waf-blocked-spike
TIMEOUT="${CHECK_TIMEOUT:-300}" # seconds
INTERVAL="${CHECK_INTERVAL:-15}"
ISSUES="repos/$REPO/issues?state=open&labels=closed-loop&creator=$OWNER&per_page=100"

# Prints the number of the issue for fingerprint $1 that was opened or commented on since $2.
find_issue() {
  local candidates number created comments
  candidates=$(gh api --paginate "$ISSUES" --jq ".[] | select(.pull_request == null
    and ((.user.login // \"\") | ascii_downcase) == \"$OWNER_LC\"
    and ((.body // \"\") | contains(\"closed-loop-fingerprint:$1\"))) | \"\(.number) \(.created_at)\"") ||
    return 0
  while read -r number created; do
    [ -n "$number" ] || continue
    if [[ ! "$created" < "$2" ]]; then
      echo "$number"
      return 0
    fi
    comments=$(gh api --paginate "repos/$REPO/issues/$number/comments?since=$2&per_page=100" \
      --jq ".[] | select(((.user.login // \"\") | ascii_downcase) == \"$OWNER_LC\"
        and ((.body // \"\") | startswith(\"Seen again\")) and .created_at >= \"$2\") | .id") ||
      return 0
    if [ -n "$comments" ]; then
      echo "$number"
      return 0
    fi
  done <<<"$candidates"
}

# Fail now, before any alarm is fired, if GitHub cannot be read.
gh api "$ISSUES" --jq 'length' >/dev/null

PRODUCTION=$(aws cloudwatch describe-alarms --region "$APP_REGION" \
  --alarm-name-prefix aidlc-closed-loop- --query 'MetricAlarms[].AlarmName' --output text |
  tr '\t' '\n' | grep -- '-production$') || {
  echo "No production alarm found in $APP_REGION. Deploy the app first." >&2
  exit 1
}

FAILED=""
PENDING=""
while read -r name region; do
  if aws cloudwatch set-alarm-state --region "$region" --alarm-name "$name" \
    --state-value OK --state-reason "closed-loop check"; then
    # A minute early, in case this machine's clock is ahead of GitHub's. BSD date, then GNU.
    fired=$(date -u -v-60S +%Y-%m-%dT%H:%M:%SZ 2>/dev/null ||
      date -u -d '60 seconds ago' +%Y-%m-%dT%H:%M:%SZ)
    if aws cloudwatch set-alarm-state --region "$region" --alarm-name "$name" \
      --state-value ALARM --state-reason "closed-loop check"; then
      fingerprint=$(printf 'cloudwatch:%s' "$name" | shasum -a 256 | cut -c1-16)
      PENDING="$PENDING$name $fingerprint $fired"$'\n'
      echo "Fired $name ($region)."
      continue
    fi
  fi
  echo "Could not fire $name ($region)." >&2
  FAILED="$FAILED$name"$'\n'
done <<<"$(
  while read -r name; do echo "$name $APP_REGION"; done <<<"$PRODUCTION"
  echo "$FIREWALL_ALARM $WAF_REGION"
)"

DEADLINE=$((SECONDS + TIMEOUT))
while [ -n "$PENDING" ]; do
  WAITING=""
  while read -r name fingerprint fired; do
    [ -n "$name" ] || continue
    number=$(find_issue "$fingerprint" "$fired")
    if [ -n "$number" ]; then
      echo "OK $name: issue #$number"
    else
      WAITING="$WAITING$name $fingerprint $fired"$'\n'
    fi
  done <<<"$PENDING"
  PENDING="$WAITING"
  [ -n "$PENDING" ] && [ "$SECONDS" -lt "$DEADLINE" ] || break
  sleep "$INTERVAL"
done

while read -r name _; do
  [ -z "$name" ] || FAILED="$FAILED$name"$'\n'
done <<<"$PENDING"

echo "Close the test issues: https://github.com/$REPO/issues?q=is%3Aopen+label%3Aclosed-loop"
if [ -n "$FAILED" ]; then
  echo "Alarms without an issue:" >&2
  printf '%s' "$FAILED" >&2
  exit 1
fi
echo "Every production alarm has its issue."
