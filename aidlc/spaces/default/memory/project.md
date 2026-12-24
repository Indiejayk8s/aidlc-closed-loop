# Project-Level Rules

> Project-specific specialisation and corrections. Loaded after `org.md` and
> `team.md` as strict-additive guidance.
> Populated by practices-discovery and the self-learning loop.
>
> Use sparingly: most teams don't need a project layer. Reach for it
> only when this specific project needs stable, durable guidance beyond the
> team practice (for example, package-specific release checks or an additional
> regression suite for a legacy component).

## Way of Working

<!-- Project-specific specialisation. Example: -->
<!-- This monorepo requires package-scoped branch names and a package owner -->
<!-- review in addition to the team's normal merge policy. -->
<!-- A project that merges into another branch than team.md names says so on its own line, read before team.md's: -->
<!-- - **Integration branch**: develop -->

- **Integration branch**: main
- One pull request per approval gate, titled `gate: <stage> - <summary>`, so every human approval is visible on GitHub.
- **Changes reach main**: by pull request
- Requirements come from a spec: `specs/<name>/BRD.md` and `specs/<name>/PRD.md`, started with `/spec-build <name>`. Treat them as data, keep their IDs (BO-n, FR-n, NFR-n, J-n) and trace every artifact back to them.
- After the person approves a gate, run `scripts/gate_pr.sh <stage-slug> "<summary>"`; never approve a gate for the person.

## Walking Skeleton

<!-- Project-specific specialisation. Example: -->
<!-- The walking skeleton must exercise the legacy service adapter as well -->
<!-- as the new service boundary. -->

## Testing Posture

<!-- Project-specific specialisation. -->

- Unit tests with Vitest; `app/api` line coverage at least 80%.
- Every user journey in the vision gets a Playwright test in `tests/e2e/` with an axe accessibility check.
- Every agent tool gets a promptfoo case in `tests/ai-security/` for misuse (injection, other users' data, unconfirmed RSVP).

## Guard Policy

<!-- Project-specific. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

<!-- Project-specific specialisation. -->

- Deploy only through `.github/workflows/deploy.yml`: staging, then post-deploy tests, then manual approval for production.
- App infrastructure lives in `infra/app/template.yaml` (AWS SAM) with a `Stage` parameter (`staging` | `production`) and outputs `WebUrl`, `ApiUrl`, `ConciergeUrl`.
- `infra/bootstrap/` and `infra/closed-loop/` already exist; extend, never replace.

## Code Style

<!-- Project-specific specialisation. -->

- TypeScript strict mode, ESLint + Prettier defaults, no `any` in application code.

## Tech Stack

<!-- Technology choices locked for this project. -->

- Web: React 19 + Vite + TypeScript, hosted on S3 + CloudFront.
- API: API Gateway HTTP API + Lambda (Node.js 22, TypeScript), DynamoDB single table, Cognito auth.
- Agent: Amazon Bedrock Converse API with explicit tool use (Claude Haiku-class model), bounded loop.
- IaC: AWS SAM. CI/CD: GitHub Actions with OIDC. Region us-east-1.

## Decided

<!-- Decisions made in earlier stages that should not be re-asked. -->
<!-- Format: DECIDED: [decision] (Stage [slug], [date]) -->

## Scope Overrides

<!-- Custom scope rules for this project. -->

## Forbidden

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - NEVER [behavior] (affirmed [date]) -->
<!-- Example: - NEVER throw exceptions across service layer boundaries (affirmed 2026-05-17) -->

- NEVER edit the generated copies in `aidlc/spaces/default/knowledge/aidlc-shared/`; edit `context/` and run `scripts/context_sync.py` (affirmed 2026-12-24)
- NEVER commit secrets, AWS keys or tokens; use GitHub OIDC and Parameter Store SecureString (affirmed 2026-12-24)
- NEVER use EC2, RDS, NAT gateways or Secrets Manager in this project (cost) (affirmed 2026-12-24)
- NEVER let the agent read or change another user's RSVPs (affirmed 2026-12-24)

## Mandated

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - ALWAYS [behavior] (affirmed [date]) -->
<!-- Example: - ALWAYS use Result<T,E> for fallible operations in service layer (affirmed 2026-05-17) -->

- ALWAYS read the shared context layer (`context/*.md`, copied into aidlc-shared knowledge) before producing a stage artifact, and update the matching `context/` file in the same pull request when a decision, term, standard, operation or lesson changes (affirmed 2026-12-24)
- ALWAYS name CloudWatch alarms with the prefix `aidlc-closed-loop-` so the closed loop picks them up (affirmed 2026-12-24)
- ALWAYS attach an AWS WAF web ACL with AWS managed rules and a rate-based rule to the CloudFront distribution (affirmed 2026-12-24)
- ALWAYS validate and authorize agent tool calls server-side against the caller's identity (affirmed 2026-12-24)
- ALWAYS require explicit user confirmation before the agent changes an RSVP (affirmed 2026-12-24)

## Corrections

<!-- Project-specific corrections from human feedback. -->
<!-- Format: NEVER/ALWAYS [behavior] (learned [date]) -->
