# Operator runbook

Everything you run, in order. Commands assume macOS with Homebrew; adjust for Linux.

## 0. Accounts and cost
- **GitHub**: personal account, public repo `aidlc-closed-loop` (free Actions, CodeQL, secret scanning).
- **Claude**: Pro or higher for Claude Code (optional: `claude setup-token` for the GitHub Action).
- **AWS**: one account in `us-east-1`. A Paid plan account with Free Tier credits enables the
  30-day GuardDuty trial; Free plan accounts run everything except GuardDuty. The bootstrap
  stack adds a budget alert (default $5/month).

## 1. Install tools
```bash
brew install git gh node awscli aws-sam-cli uv
curl -fsSL https://claude.ai/install.sh | bash          # Claude Code
curl -fsSL https://github.com/awslabs/aidlc-workflows/releases/latest/download/install.sh -o /tmp/aidlc-install.sh
less /tmp/aidlc-install.sh && sh /tmp/aidlc-install.sh   # AI-DLC (review first)
gh auth login && aws configure sso                       # or your usual AWS sign-in
```

## 2. Put the repo on GitHub
```bash
cd aidlc-closed-loop
gh repo create aidlc-closed-loop --public --source . --push
gh api -X PUT repos/{owner}/aidlc-closed-loop/environments/staging >/dev/null
gh api -X PUT repos/{owner}/aidlc-closed-loop/environments/production \
  -F "reviewers[][type]=User" -F "reviewers[][id]=$(gh api user -q .id)" >/dev/null
```
Then in **Settings → Branches**, protect `main`: require PRs and the `CI` and `Security` checks.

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

## 6. Plan with BMad
```text
claude
/aidlc --doctor                 # approve hooks when prompted, then restart Claude Code
bmad setup                      # once; keeps _bmad/custom/rules.toml
/bmad-agent-analyst  read docs/intent/vision.md and challenge it
/bmad-agent-pm       write the PRD for the MVP in docs/intent/vision.md
/bmad-agent-ux-designer  UX spec for the PRD
/bmad-agent-architect    architecture within context/technical-environment.md
/bmad-agent-po       create the initiative, epics and stories
```
Update `context/product.md` and `context/decisions.md` with what planning settled, then
`python3 scripts/context_sync.py` and open a PR `gate: plan - PRD and architecture`.

## 7. Build with AI-DLC
```text
/aidlc mvp Read _bmad-output/<initiative>/prd.md and docs/intent/vision.md and build what they describe
```
At each approval gate: commit the stage's artifacts on a branch, open a PR
`gate: <stage> - <summary>`, wait for CI and Security, merge. Use `/aidlc --status` to see
where you are. Merging to `main` deploys to staging, runs the UX, performance, DAST and AI
security tests, and waits for your approval before production.

For the staging AI security tests, create a test member token once the app exists:
```bash
tests/ai-security/get-test-token.sh <user-pool-id> <app-client-id> | gh secret set STAGING_TEST_TOKEN
```

## 8. Operate and close the loop
- Watch the `closed-loop` issue label. For each issue run the suggested command, e.g.
  `/aidlc security-patch Fix #12: WAF blocked-request spike on /api/v1/concierge`.
- The fix PR adds the lesson to `context/lessons.md` and says `Fixes #12`.
- After each epic: `/bmad-retrospective <epic>`; promote must-never-break lessons into
  `aidlc/spaces/default/memory/project.md`.

## 9. Tear down (stop all cost)
```bash
for s in app-production app-staging feedback bootstrap; do
  aws cloudformation delete-stack --stack-name aidlc-closed-loop-$s; done
```
The CloudTrail bucket is retained by design; empty and delete it manually if you want.
