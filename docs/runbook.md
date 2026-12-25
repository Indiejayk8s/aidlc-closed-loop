# Operator runbook

Everything you run, in order. Commands assume macOS with Homebrew; adjust for Linux.

## 0. Accounts and cost
- **GitHub**: personal account, public repo `aidlc-closed-loop` (free Actions, CodeQL, secret scanning).
- **Claude**: Pro or higher for Claude Code (optional: `claude setup-token` for the GitHub Action).
- **AWS**: one account in `us-east-2`. A Paid plan account with Free Tier credits enables the
  30-day GuardDuty trial; Free plan accounts run everything except GuardDuty. The bootstrap
  stack adds a budget alert (default $20/month; AWS WAF alone costs about $9/month).

## 1. Install tools
```bash
brew install git gh node awscli aws-sam-cli uv
curl -fsSL https://claude.ai/install.sh | bash          # Claude Code
curl -fsSL https://github.com/awslabs/aidlc-workflows/releases/latest/download/install.sh -o /tmp/aidlc-install.sh
less /tmp/aidlc-install.sh && sh /tmp/aidlc-install.sh   # AI-DLC (review first)
gh auth login && aws configure sso                       # or your usual AWS sign-in
```

## 2. GitHub settings (once)
```bash
git clone https://github.com/<github-user>/aidlc-closed-loop ~/Projects/aidlc-closed-loop
cd ~/Projects/aidlc-closed-loop
scripts/setup-github.sh
```
It turns on auto-merge, secret scanning with push protection, Dependabot, private
vulnerability reporting, the `staging` and `production` environments (you are production's
required reviewer) and branch protection on `main` with the required checks. All of these
are free for a public repository.

## 3. AWS bootstrap (once)
```bash
scripts/bootstrap-aws.sh <github-user> <your-email>      # OIDC role, CloudTrail, budget
gh variable set AWS_DEPLOY_ROLE_ARN --body '<role ARN printed above>'
```
Confirm the budget email subscription AWS sends you.

## 4. Closed loop (once)
1. Create a fine-grained GitHub token: repository access **only** `aidlc-closed-loop`,
   permission **Issues: read and write**, 90-day expiry.
2. Store it and deploy:
```bash
read -rs GH_TOKEN && aws ssm put-parameter --name /aidlc-closed-loop/github-token \
  --type SecureString --value "$GH_TOKEN" --overwrite && unset GH_TOKEN
scripts/deploy-closed-loop.sh <github-user>              # add 'true' to enable GuardDuty (Paid plan)
aws cloudwatch set-alarm-state --alarm-name aidlc-closed-loop-loop-test \
  --state-value ALARM --state-reason "closed-loop smoke test"
```
An issue labeled `closed-loop` should appear within a minute. Close it.

## 5. Optional: Claude in GitHub
In Claude Code inside the repo, run `/install-github-app`, or run `claude setup-token` and
save the token as the secret `CLAUDE_CODE_OAUTH_TOKEN`. This turns on PR review and
closed-loop triage; both read the same context layer.

## 6. Write or bring a spec
The pipeline builds from a spec: `specs/<name>/BRD.md` (why) and `specs/<name>/PRD.md` (what).
`specs/event-concierge/` is a ready sample; skip to step 7 to run it.
```bash
git switch -c spec/<name>
cp -r specs/_templates specs/<name>          # fill in BRD.md and PRD.md
python3 scripts/spec_check.py specs/<name>    # fix every error locally
git add specs/<name> && git commit -m "spec: <name>" && git push -u origin spec/<name>
gh pr create --fill
```
The **Spec intake** check comments its report on the PR; merge when it is green. A BRD or
PRD in Word or PDF: ask Claude Code to rewrite it into the templates first. To have it
challenged before you submit, use `/bmad-agent-analyst` (BRD) or `/bmad-agent-pm` (PRD).

## 7. Build it (switch to Claude Code here)
```text
cd ~/Projects/aidlc-closed-loop && git switch main && git pull
claude
/aidlc --doctor                 # first time: approve the hooks, then fully restart Claude Code
/spec-build event-concierge     # or your spec name; add "feature" to include the Operation phase
```
AI-DLC asks its questions and stops at each gate. **Approve in the chat** (from your Mac, or
Claude Code on the web or your phone). Each approval runs `scripts/gate_pr.sh`, which opens
`gate: <stage> - <summary>` and auto-merges it once the checks pass. `/aidlc --status` shows
where you are. Merging the code deploys to staging, runs the UX, performance, DAST and AI
security tests, and waits for **your approval of the `production` environment**; production
deploys the same signed build after verifying it.

For the staging AI security tests, create a test member token once the app exists:
```bash
tests/ai-security/get-test-token.sh <user-pool-id> <app-client-id> | gh secret set STAGING_TEST_TOKEN
```

## 8. Operate and close the loop
- Watch the `closed-loop` issue label. For each issue run the suggested command, e.g.
  `/aidlc security-patch Fix #12: WAF blocked-request spike on /api/v1/concierge`.
  Open its PR with `scripts/gate_pr.sh <stage> "<summary>" --no-auto-merge` and merge it yourself.
- The fix PR adds the lesson to `context/lessons.md` and says `Fixes #12`.
- After each spec ships: `/bmad-retrospective`; promote must-never-break lessons into
  `aidlc/spaces/default/memory/project.md`.

## 9. Tear down (stop all cost)
```bash
for s in app-production app-staging feedback bootstrap; do
  aws cloudformation delete-stack --stack-name aidlc-closed-loop-$s; done
```
The CloudTrail bucket is retained by design; empty and delete it manually if you want.
