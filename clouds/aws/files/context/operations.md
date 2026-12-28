# Operations context

## Environments
| Env | Stack | Deployed by | Gate |
|---|---|---|---|
| staging | `aidlc-closed-loop-app-staging` | `deploy.yml` on push to `main` | CI + Security green |
| production | `aidlc-closed-loop-app-production` | `deploy.yml` after staging tests, using the staging build after `gh attestation verify` | Required reviewer on the `production` environment |

Supporting stacks (deployed from the operator's machine): `aidlc-closed-loop-bootstrap`
(OIDC role, CloudTrail, budget) and `aidlc-closed-loop-feedback` (closed loop).

## Service levels (targets)
<!-- Set yours. Example: availability of `/api/v1/*` 99.5% monthly; p95 latency under 800 ms. -->

## Alarms (names must start with `aidlc-closed-loop-`)
The app's alarms carry a stage suffix (`-staging` or `-production`), because both stages share
one account and region. The loop-test alarm has none, and neither does the firewall alarm, because
the firewall is shared. Staging alarms open no issues.

| Alarm | Signal | Route |
|---|---|---|
| `aidlc-closed-loop-api-5xx` | API 5xx rate above 2% for 5 min | bugfix |
| `aidlc-closed-loop-lambda-errors` | Any function errors above 5 in 5 min | bugfix |
| `aidlc-closed-loop-latency-p95` | p95 above SLO for 15 min | bugfix |
| `aidlc-closed-loop-waf-blocked-spike` | WAF blocked requests spike | security-patch |
| `aidlc-closed-loop-bedrock-throttles` | Model calls throttled (AI agent only) | bugfix |
| `aidlc-closed-loop-agent-refusal-spike` | AI agent refusals spike (AI agent only) | security-patch |
| `aidlc-closed-loop-loop-test` | Manual smoke test of the loop | none (close the issue) |

GuardDuty findings with severity 4 or higher always route to **security-patch**.

## Runtime security baseline
AWS WAF (managed rules + rate limit) on CloudFront, API Gateway throttling, least-privilege
IAM per function, CloudTrail (all regions), GuardDuty on Paid plan accounts, encryption at
rest, TLS only, budget alert at the configured monthly amount.

## Closed-loop routing
1. Feedback Lambda opens/updates an issue labeled `closed-loop`, `source:*`, `severity:*`, `kind:*`.
   It shows only the alarm name or finding type, severity, time, region and finding ID, and a repeat
   comments only on an issue the repository owner created. When the loop itself fails
   (`closed-loop-feedback-errors`, `closed-loop-feedback-dlq`) the operator is emailed; runbook
   section 4 covers replay.
2. `loop-triage.yml` (if a Claude token is set) comments a diagnosis and labels `triage:*`.
3. Operator runs `/aidlc security-patch Fix #N: ...` or `/aidlc bugfix Fix #N: ...` in Claude Code.
4. The fix PR adds the lesson to `context/lessons.md`; merging closes the issue (`Fixes #N`).
