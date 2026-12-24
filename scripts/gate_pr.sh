#!/usr/bin/env bash
# Commit the work of one approved AI-DLC gate and open its pull request.
#
# Usage: scripts/gate_pr.sh <stage-slug> "<one-line summary>" [--no-auto-merge]
#   stage-slug  lowercase letters, digits and dashes, e.g. requirements-analysis
#
# Run it only after the person approved the gate in Claude Code (AI-DLC records who
# approved). The PR is titled "gate: <stage> - <summary>". With auto-merge on (default),
# it merges by itself once the required checks pass. If the previous gate's PR is still
# open, the new branch stacks on it; GitHub retargets it to main when that one merges.
# Closed-loop fixes do not use auto-merge (D-003): pass --no-auto-merge.
set -euo pipefail

stage="${1:?stage slug, e.g. requirements-analysis}"
summary="${2:?one-line summary}"
auto=true
[ "${3:-}" = "--no-auto-merge" ] && auto=false
[[ "$stage" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || { echo "Stage slug must be lowercase letters, digits and dashes." >&2; exit 2; }

cd "$(git rev-parse --show-toplevel)"
gh auth status >/dev/null 2>&1 || { echo "gh is not signed in: run gh auth login." >&2; exit 2; }

current="$(git branch --show-current)"
base=main
if [[ "$current" == gate/* ]] && [ "$(gh pr view "$current" --json state -q .state 2>/dev/null || true)" = "OPEN" ]; then
  base="$current"
fi

branch="gate/$(date +%Y%m%d-%H%M%S)-$stage"
git switch -q -c "$branch"
git add -A

abort() { echo "$1" >&2; git reset -q; git switch -q "$current"; git branch -q -D "$branch"; exit "$2"; }

git diff --cached --quiet && abort "Nothing to commit for this gate." 1

# Last check before anything leaves this machine (gitleaks and GitHub push protection run again).
if git diff --cached -U0 | grep -nE '^\+.*(AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|sk-ant-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})' >&2; then
  abort "Possible secret in the staged changes above. Nothing was committed or pushed." 3
fi
if grep -qE '(^|/)\.env($|\.)|settings\.local\.json$' <<<"$(git diff --cached --name-only)"; then
  abort "A local settings or .env file is staged. Nothing was committed or pushed." 3
fi
python3 scripts/context_sync.py --check >/dev/null 2>&1 \
  || abort "Context layer is out of sync: run python3 scripts/context_sync.py, then retry." 4

title="gate: $stage - $summary"
git commit -q -m "$title"
git push -q -u origin "$branch"

intent="$(cat aidlc/spaces/default/intents/active-intent 2>/dev/null || echo unknown)"
body="$(cat <<EOF
## AI-DLC gate

- **Stage:** \`$stage\`
- **Approved in:** Claude Code (AI-DLC audit: \`aidlc/spaces/default/intents/$intent/audit/\`)
- **Intent:** \`aidlc/spaces/default/intents/$intent/\`

## What was approved

$summary

## Evidence
- [x] Approved by a person in AI-DLC (recorded as \`GATE_APPROVED\` in the audit)
- [x] Local secret and context-drift checks passed
- [ ] CI, Security and Spec intake checks green (required before merge)
EOF
)"

url="$(gh pr create --base "$base" --head "$branch" --title "$title" --body "$body")"
echo "$url"
if $auto; then
  gh pr merge "$url" --auto --merge --delete-branch >/dev/null 2>&1 \
    && echo "Auto-merge is on: it merges when the required checks pass." \
    || echo "Auto-merge is not available yet (run scripts/setup-github.sh once). Merge the PR when checks pass."
fi
