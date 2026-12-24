<!-- GENERATED from context/decisions.md by scripts/context_sync.py. Do not edit here; edit context/decisions.md and re-run the script. -->

# Decision log

> Accepted decisions that agents must not re-ask or contradict. One line each, newest first,
> with a link to the full ADR (AI-DLC writes ADRs under `aidlc/spaces/default/intents/`).
> Format: `- D-NNN (YYYY-MM-DD): decision. Why. [ADR link]`

- D-004 (2026-12-24): One shared context layer in `context/`, synced to every agent by `scripts/context_sync.py`. AI-DLC works end to end only when all agents share the same facts.
- D-003 (2026-12-24): Closed loop via EventBridge → feedback Lambda → GitHub issue (label `closed-loop`); fixes go through `/aidlc security-patch` or `/aidlc bugfix`. Never auto-merge.
- D-002 (2026-12-24): GitHub Actions deploys with OIDC only; staging first, production behind a required reviewer. No stored AWS keys.
- D-001 (2026-12-24): Serverless on AWS (CloudFront + S3, API Gateway HTTP API, Lambda Node.js 22, DynamoDB, Cognito, Bedrock) with AWS SAM, region us-east-1, to fit Free Tier credits.
