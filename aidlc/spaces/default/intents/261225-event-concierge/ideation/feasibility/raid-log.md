# RAID Log: Event Concierge

Upstream: [intent-statement](../intent-capture/intent-statement.md).

## Risks

| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| R1 | The account's service control policy blocks a region that the `us.` profile routes to (hypothesis: it already blocks CloudFormation in us-east-1) | Med | High | Make one real model call at the start of Construction |
| R2 | Prompt injection makes the concierge act without confirmation | Med | High | Server-side confirmation check, promptfoo misuse cases, refusal alarm |
| R3 | Abuse drives model cost past the budget | Low | Med | Sign-in, throttling, token cap, budget alert |
| R4 | The concierge invents events | Med | Med | Answer only from `search_events` results and test it |

## Assumptions

| ID | Assumption |
|---|---|
| A1 | A Haiku-class model answers event questions well enough |
| A2 | Seeded sample events demonstrate every journey |

## Issues

| ID | Issue | Owner |
|---|---|---|
| I1 | No closed-loop feedback stack found in us-east-2 | Operator, before the first staging deploy |
| I2 | `STAGING_TEST_TOKEN` secret is not set | Operator, before post-deploy tests |
| I3 | `scripts/context_sync.py` needs Python 3.11 or later; `scripts/gate_pr.sh` reports context drift under an older `python3` | Build |

## Dependencies

| ID | Dependency |
|---|---|
| D1 | Amazon Bedrock model access in the AWS account |
| D2 | GitHub Actions with OIDC to AWS (bootstrap stack present) |
| D3 | Closed-loop stack deployed (I1) |
