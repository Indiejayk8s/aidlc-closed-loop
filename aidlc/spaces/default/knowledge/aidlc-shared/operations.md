<!-- GENERATED from context/operations.md by scripts/context_sync.py. Do not edit here; edit context/operations.md and re-run the script. -->

# Operations context

`scripts/use-cloud.sh <name>` replaces this file with the chosen cloud's version.

## Environments
| Env | Deployed by | Gate |
|---|---|---|
| staging | the cloud's `deploy.yml` on push to `main` | CI + Security green |
| production | the same workflow, using the staging build | Required reviewer on the `production` environment |

## Service levels (targets)
<!-- Set yours. Example: availability of `/api/v1/*` 99.5% monthly; p95 latency under 800 ms. -->

## Alarms (names must start with `aidlc-closed-loop-`)
| Signal | Route |
|---|---|
| API error rate, service errors, p95 latency, model throttles | bugfix |
| Blocked-request spike, AI agent refusal spike, threat findings | security-patch |

## Closed-loop routing
1. The cloud add-on turns a finding into an issue labeled `closed-loop`, showing only basic
   facts, and tells the operator when the loop itself fails.
2. `loop-triage.yml` (if a Claude token is set) comments a diagnosis and labels `triage:*`.
3. The operator runs `/aidlc security-patch Fix #N: ...` or `/aidlc bugfix Fix #N: ...`.
4. The fix PR adds the lesson to `context/lessons.md`; merging closes the issue (`Fixes #N`).
