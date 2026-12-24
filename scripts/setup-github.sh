#!/usr/bin/env bash
# One-time GitHub settings for the pipeline. Run from your machine with gh signed in as the
# repository owner. Safe to run again.
#
# Usage: scripts/setup-github.sh [owner/repo]
#
# Sets:
#   - merge options: auto-merge on, merge commits (gate PRs stack), delete merged branches
#   - free GitHub Advanced Security for public repos: secret scanning + push protection,
#     Dependabot alerts and security updates, private vulnerability reporting
#   - environments: staging and production (main only); you are production's required reviewer
#   - branch protection on main: pull request required, required checks, no force-push,
#     applies to admins too. 0 required approvals: GitHub does not let you approve your own
#     PR, so the human approval is recorded by AI-DLC (gates) and the production environment.
set -euo pipefail

REPO="${1:-$(gh repo view --json nameWithOwner -q .nameWithOwner)}"
ME="$(gh api user -q .id)"
echo "Configuring $REPO"

echo "- merge options"
gh api -X PATCH "repos/$REPO" --silent \
  -F allow_auto_merge=true -F allow_merge_commit=true -F allow_squash_merge=true \
  -F allow_rebase_merge=false -F delete_branch_on_merge=true

echo "- secret scanning and push protection"
gh api -X PATCH "repos/$REPO" --silent --input - <<'JSON'
{"security_and_analysis": {
  "secret_scanning": {"status": "enabled"},
  "secret_scanning_push_protection": {"status": "enabled"}}}
JSON

echo "- Dependabot alerts, security updates, private vulnerability reporting"
gh api -X PUT "repos/$REPO/vulnerability-alerts" --silent
gh api -X PUT "repos/$REPO/automated-security-fixes" --silent
gh api -X PUT "repos/$REPO/private-vulnerability-reporting" --silent

echo "- environments"
gh api -X PUT "repos/$REPO/environments/staging" --silent --input - <<'JSON'
{"deployment_branch_policy": {"protected_branches": true, "custom_branch_policies": false}}
JSON
gh api -X PUT "repos/$REPO/environments/production" --silent --input - <<JSON
{"reviewers": [{"type": "User", "id": $ME}],
 "deployment_branch_policy": {"protected_branches": true, "custom_branch_policies": false}}
JSON

echo "- branch protection on main"
# Job names from ci.yml, security.yml and spec-intake.yml. Jobs skipped by an 'if' count as passed.
gh api -X PUT "repos/$REPO/branches/main/protection" --silent --input - <<'JSON'
{
  "required_status_checks": {"strict": false, "contexts": [
    "context-layer", "detect", "web", "api", "feedback-lambda", "sam-validate",
    "codeql (javascript-typescript)", "codeql (python)", "codeql (actions)",
    "dependency-review", "secrets", "iac", "spec-check"]},
  "enforce_admins": true,
  "required_pull_request_reviews": {"required_approving_review_count": 0, "dismiss_stale_reviews": true},
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_conversation_resolution": true
}
JSON

echo "Done. Check Settings > Branches, Environments and Code security in GitHub."
echo "If the dependency-review check fails with 'Forbidden', turn on Dependency graph under"
echo "Settings > Code security (it is free for public repos), then re-run the check."
