<!-- GENERATED from context/technical-environment.md by scripts/context_sync.py. Do not edit here; edit context/technical-environment.md and re-run the script. -->

# Technical Environment

The framework's cloud-neutral defaults. Before the first build, pick a cloud with
`scripts/use-cloud.sh <name>` (see `clouds/README.md`), which replaces this file with that
cloud's version.

Part of the shared context layer (`context/`), read by every agent. The few rules that must
never be broken are repeated in `aidlc/spaces/default/memory/project.md`.

## Project Technical Summary

Greenfield web app, optionally with an AI agent. One repository. Infrastructure as code.
CI/CD on GitHub Actions, signing in to the cloud with short-lived identity (OIDC). Two
environments: `staging` and `production` (production behind a manual approval).

**Cloud: not chosen yet.** If a stage needs cloud services before one is chosen, ask.

Repository layout the build must follow:

| Path | Contents |
|---|---|
| `app/web/` | React + TypeScript single-page app (Vite) |
| `app/api/` | TypeScript (Node.js 22) REST API and any agent |
| `infra/app/` | Infrastructure as code for the app, per stage |
| `tests/e2e/` | Playwright end-to-end and accessibility tests (already scaffolded) |
| `tests/perf/` | k6 smoke/load test (already scaffolded) |
| `tests/ai-security/` | promptfoo tests for an AI agent (already scaffolded) |

## Programming Languages and Libraries

- TypeScript (strict mode) for application code; no plain JavaScript.
- Web: React 19, Vite, React Router, Testing Library, Vitest.
- API: Zod for input validation, Vitest.
- Tests: Playwright with `@axe-core/playwright`, k6, promptfoo.
- Prohibited: agent frameworks that hide prompts or tool calls from logs, and any library with
  a known critical CVE.

## Architecture and Patterns

- Static web hosting behind a CDN, with `/api/*` routed to the API. Prefer managed,
  pay-per-use services that cost little when idle.
- JSON REST under `/api/v1`; Zod-validated input; errors as
  `{ "error": { "code", "message" } }`; OpenAPI file at `app/api/openapi.yaml`.
- AI agent (if any): an explicit, bounded loop (limit tool turns and time). Every tool is
  `read-only` or `requires confirmation`; the model never sets confirmation itself. Tools run
  with the caller's identity.
- Keep personal data to the minimum. Accessible (WCAG 2.2 AA) and responsive.

## Security

- Managed sign-in; role checks happen server-side.
- Encryption at rest, TLS only, storage private by default.
- No secrets in code or workflow files; runtime secrets in the cloud's secret store.
- A web application firewall with managed rules and a rate limit, API throttling,
  least-privilege identities, an audit log of cloud actions and a budget alert.
- Alarms named with the prefix `aidlc-closed-loop-`: API error rate, function or service
  errors, p95 latency, blocked-request spike and, with an AI agent, model throttles and
  refusal spikes.
- AI (OWASP Top 10 for LLM Applications): all user and stored text is untrusted model input;
  tool calls are validated and authorized server-side; cap tokens and requests to limit cost.

## Testing

- Unit tests with Vitest, at least 80% line coverage for `app/api`.
- Playwright for every journey `J-n` in the spec with axe checks, k6 (p95 under 800 ms for
  non-agent routes), OWASP ZAP and promptfoo against staging.
- CodeQL, dependency review, gitleaks and Checkov on every pull request.
- `scripts/spec_check.py` on every pull request.

## Pipeline gates

The pipeline starts from a spec (`specs/<name>/`). A person approves every AI-DLC gate; each
approval becomes a `gate:` pull request that merges only when the checks pass. Staging builds
and signs the artifact; production deploys that same artifact after verifying it, once staging
tests pass and a person approves.
