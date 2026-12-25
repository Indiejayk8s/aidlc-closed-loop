<!-- GENERATED from context/decisions.md by scripts/context_sync.py. Do not edit here; edit context/decisions.md and re-run the script. -->

# Decision log

> Accepted decisions that agents must not re-ask or contradict. One line each, newest first,
> with a link to the full ADR (AI-DLC writes ADRs under `aidlc/spaces/default/intents/`).
> Format: `- D-NNN (YYYY-MM-DD): decision. Why. [ADR link]`

- D-014 (2026-12-24): The app stays in us-east-2; only the CloudFront web ACL is created in us-east-1, directly through WAF and not CloudFormation, tried first in the first unit, stopping if the account refuses. [units](../aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md)
- D-013 (2026-12-24): One Events component owns events and bookings; the concierge changes bookings only through it, and only by a server-stored proposal that the member's confirmation uses once (the model never sets confirmation). [ADRs](../aidlc/spaces/default/intents/261225-event-concierge/inception/domain-design/decisions.md)
- D-012 (2026-12-24): The web app is styled with plain CSS and a few components of our own over native HTML controls (no component library), with two layouts split at 768px. [design mapping](../aidlc/spaces/default/intents/261225-event-concierge/inception/refined-mockups/design-system-mapping.md)
- D-011 (2026-12-24): The operator adds organizers to the Cognito group in AWS (no screen); no event cancellation or deletion in the MVP; event dates use one group time zone set by configuration; new members verify their email before signing in. [requirements](../aidlc/spaces/default/intents/261225-event-concierge/inception/requirements-analysis/requirements.md)
- D-010 (2026-12-24): A bad production release is undone by the operator redeploying the last good build by hand (no automatic rollback; steps not yet written). Gate PRs use merge commits so stacked gates work; unit work is squash-merged. [team.md](../aidlc/spaces/default/memory/team.md)
- D-009 (2026-12-24): Deploy region is us-east-2; replaces the region in D-001. The AWS account's service control policy denies CloudFormation in us-east-1. Bedrock model availability there is not yet checked.
- D-008 (2026-12-24): Build once, deploy everywhere. Staging builds, signs (SLSA provenance) and keeps an SBOM; production deploys that artifact only after `gh attestation verify`. Proves production runs exactly what staging tested.
- D-007 (2026-12-24): Use the free GitHub security features for public repos (code scanning, secret scanning with push protection, dependency review, Dependabot, private vulnerability reporting) plus zizmor and OpenSSF Scorecard; `scripts/setup-github.sh` applies the settings and branch protection.
- D-006 (2026-12-24): Event Concierge sample spec settles the open questions: the concierge starts fresh each session (transcripts kept 7 days for audit only), only signed-in members may use it, and the model is a Claude Haiku-class model set by configuration. See `specs/event-concierge/PRD.md`.
- D-005 (2026-12-24): Spec-driven pipeline. Input is `specs/<name>/BRD.md` + `PRD.md` from `specs/_templates/`, merged through a PR that passes `scripts/spec_check.py`; `/spec-build <name>` starts AI-DLC from them. A person approves every AI-DLC gate in Claude Code (AI-DLC refuses automated approvals by design); `scripts/gate_pr.sh` turns each approval into a `gate:` PR that auto-merges when required checks pass. Closed-loop fix PRs stay manual (D-003).
- D-004 (2026-12-24): One shared context layer in `context/`, synced to every agent by `scripts/context_sync.py`. AI-DLC works end to end only when all agents share the same facts.
- D-003 (2026-12-24): Closed loop via EventBridge → feedback Lambda → GitHub issue (label `closed-loop`); fixes go through `/aidlc security-patch` or `/aidlc bugfix`. Never auto-merge.
- D-002 (2026-12-24): GitHub Actions deploys with OIDC only; staging first, production behind a required reviewer. No stored AWS keys.
- D-001 (2026-12-24): Serverless on AWS (CloudFront + S3, API Gateway HTTP API, Lambda Node.js 22, DynamoDB, Cognito, Bedrock) with AWS SAM, region us-east-1, to fit Free Tier credits.
