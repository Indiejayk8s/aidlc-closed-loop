# Risk and Sequencing Rationale

A Bolt is one build pass over a piece of the work, ending in something that runs.

## Why this order

Thin slice first (team rule), with the biggest risks at its start. After that the dependency chain leaves one possible order, so no scoring model is used. No Bolt deviates from the dependency order.

## Risks

| Risk | Bolt | Response |
|---|---|---|
| Account refuses the us-east-1 firewall | 1 | try first; stop and ask |
| AI model not available in us-east-2 | 1 | call it early; stop and ask |
| Cost above 20 USD, two firewalls | 1 | check the price at Infrastructure Design before creating |
| Model changes a booking unconfirmed | 3 | server-side single-use confirmation and misuse tests |
| AI security tests fail on an expired token | 1 onwards | refresh the token, or fetch it in the job |
| Production has no rollback steps | 1 onwards | write the manual redeploy steps in the pipeline stage |

## Heuristic

Walking skeleton first, risk first within it (Cockburn).
