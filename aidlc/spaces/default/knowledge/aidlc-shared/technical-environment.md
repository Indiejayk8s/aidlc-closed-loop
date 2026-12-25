<!-- GENERATED from context/technical-environment.md by scripts/context_sync.py. Do not edit here; edit context/technical-environment.md and re-run the script. -->

# Technical Environment: aidlc-closed-loop

Part of the shared context layer (`context/`), read by every agent. The few rules that must
never be broken are repeated in `aidlc/spaces/default/memory/project.md`.

## Project Technical Summary

Greenfield serverless web app on AWS with an AI agent. One repository. Infrastructure as
code with AWS SAM. CI/CD on GitHub Actions with OIDC to AWS (no stored AWS keys). Two
environments: `staging` and `production` (production behind a manual approval).

Repository layout the build must follow:

| Path | Contents |
|---|---|
| `app/web/` | React + TypeScript single-page app (Vite) |
| `app/api/` | Lambda handlers (TypeScript, Node.js 22) for the REST API and the agent |
| `infra/app/template.yaml` | SAM template for the app stack (parameter `Stage`) |
| `infra/closed-loop/` | Already provided: EventBridge + feedback Lambda. Do not rebuild. |
| `infra/bootstrap/` | Already provided: GitHub OIDC role and budget. Do not rebuild. |
| `tests/e2e/` | Playwright end-to-end and accessibility tests (already scaffolded) |
| `tests/perf/` | k6 smoke/load test (already scaffolded) |
| `tests/ai-security/` | promptfoo tests for the agent (already scaffolded) |

## Programming Languages

### Required
- TypeScript (strict mode) for `app/web` and `app/api`.
- YAML for SAM templates and workflows.

### Permitted with justification
- Python 3.12 for operational tooling (the feedback Lambda already uses it).

### Prohibited
- Plain JavaScript for application code.

## Frameworks and Libraries

### Required
- Web: React 19, Vite, React Router, Testing Library, Vitest.
- API: AWS SDK for JavaScript v3, Zod for input validation, Vitest.
- Agent: Amazon Bedrock Converse API with tool use (`@aws-sdk/client-bedrock-runtime`).
- Tests: Playwright with `@axe-core/playwright`, k6, promptfoo.

### Prohibited
- Agent frameworks that hide prompts or tool calls from logs (keep the agent loop explicit).
- Any library with a known critical CVE (Dependabot and dependency review block these).

## Cloud Environment

AWS, region `us-east-2`, one account (D-009).

### Allowed services
API Gateway (HTTP API), Lambda, DynamoDB (on-demand), S3 + CloudFront (web hosting),
Cognito user pools, Amazon Bedrock (Claude Haiku-class model), CloudWatch (logs, metrics,
alarms, dashboard), AWS WAF (on CloudFront and API), CloudTrail, EventBridge,
Systems Manager Parameter Store, IAM. GuardDuty when the account is on a Paid plan.

### Disallowed services
EC2, RDS, NAT gateways, ECS/EKS, OpenSearch, Secrets Manager (use Parameter Store
SecureString instead; it is free), anything not on the allowed list without an ADR.

## Architecture and Patterns

- **Shape**: CloudFront serves the SPA from a private S3 bucket (origin access control)
  and routes `/api/*` to an API Gateway HTTP API. Lambda per route group. DynamoDB single
  table (`pk`/`sk`, one GSI for events by date).
- **API standards**: JSON REST under `/api/v1`; Zod-validated input; errors as
  `{ "error": { "code", "message" } }`; OpenAPI file at `app/api/openapi.yaml`.
- **Agent**: `POST /api/v1/concierge` runs a bounded agent loop (max 5 tool turns, 30 s
  timeout). Tools: `search_events(query, dateFrom, dateTo, topic)` read-only;
  `manage_rsvp(action, eventId)` requires confirmation: the model only proposes, the server
  stores the proposal, and the user's button press or "yes" acts on it once (D-013). The
  model never sets confirmation itself. Tools run with the caller's identity; the agent
  never sees other users' data.
- **Data**: no personal data beyond email and display name. TTL on chat transcripts (7 days).
- **Frontend**: accessible (WCAG 2.2 AA), responsive, works without the chat panel.

## Security

### Sign-in and access
Cognito user pool; groups `member` and `organizer`; API uses a JWT authorizer.
Organizer-only routes check the group claim server-side.

### Data protection
DynamoDB and S3 encryption at rest (AWS-managed keys); TLS only; S3 bucket private.

### Secrets
No secrets in code or workflow files. Runtime secrets in Parameter Store SecureString.
CI authenticates to AWS through GitHub OIDC only.

### AI-specific (OWASP Top 10 for LLM Applications)
- Treat all user and event text as untrusted input to the model (prompt injection).
- System prompt states scope; the agent refuses off-topic, harmful, or data-exfiltration
  requests. Never reveal the system prompt or other users' RSVPs.
- Tool calls validated server-side (Zod) and authorized against the caller, never trusted
  from model output alone. Excessive agency limited by the confirmation rule above.
- Cap tokens per request and requests per user (API Gateway throttling) to limit cost.

### Runtime security (must be in `infra/app/template.yaml`)
- AWS WAF web ACL with AWS managed rule groups (Common, KnownBadInputs, IP reputation)
  and a rate-based rule, attached to the CloudFront distribution. Exception (D-014): a
  CloudFront web ACL can only exist in us-east-1, so it is created there directly through
  the WAF service; the app template only references it, and its alarm is forwarded to
  us-east-2. If the account refuses, stop and ask.
- API Gateway default route throttling.
- Least-privilege IAM role per function.
- CloudWatch alarms named with the prefix `aidlc-closed-loop-` (the closed loop watches
  this prefix): API 5xx rate, Lambda errors, p95 latency, WAF blocked-request spike,
  Bedrock throttles, agent refusal spike.

## Testing

- **Unit**: Vitest for web and API, coverage at least 80% lines for `app/api`.
- **Integration**: API handlers against DynamoDB Local in CI.
- **End-to-end and UX**: Playwright tests for every journey `J-n` in the spec, with axe accessibility checks
  (no serious or critical violations), run against staging.
- **Performance**: k6 smoke against staging (p95 under 800 ms for non-agent routes).
- **Security**: CodeQL, dependency review, gitleaks, Checkov on `infra/`, OWASP ZAP baseline
  against staging, promptfoo agent tests against staging.
- **Specs**: `scripts/spec_check.py` on every pull request (Spec intake workflow): every
  requirement traces to a business objective, has Given/When/Then criteria, every NFR has a
  numeric target, every agent tool declares `read-only` or `requires confirmation`.

### Pipeline gates
The pipeline starts from a spec (`specs/<name>/BRD.md` + `PRD.md`, D-005). A person approves
every AI-DLC gate in Claude Code; each approval becomes a `gate:` pull request. A pull request
merges only when the CI, Security and Spec intake checks pass (branch protection, D-007).
Staging builds and signs the artifact; production deploys that same artifact after verifying
its provenance, and only after staging tests pass and a human approves the `production`
environment (D-008).
