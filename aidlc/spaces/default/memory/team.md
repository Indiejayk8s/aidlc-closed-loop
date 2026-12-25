# Team-Level Rules

> This team's affirmed practices and corrections. Loaded after `org.md` as
> strict-additive guidance.
> Populated by the practices-discovery affirmation gate. Edit at the gate,
> not directly.

## Way of Working

- We work trunk-based: short-lived branches off `main`, and every change reaches `main` through a pull request. We never push to it directly.
- Approval (gate) pull requests are merged with a merge commit, so that stacked gate PRs keep working. Unit work is squash-merged.
- Each AI-DLC approval gate gets its own pull request, `gate: <stage> - <summary>`, opened with `scripts/gate_pr.sh` after a person approves. A gate PR auto-merges once the required checks pass, and stacks on the previous gate PR if that one is still open.
- Closed-loop fix PRs are merged by a person, never automatically.
- Construction Bolts (one unit of build work each) squash-merge into `main`, one commit per Bolt.
- Work starts from a spec (`specs/<name>/BRD.md` and `PRD.md`), and we keep its IDs traceable.
- **Integration branch**: main
- **Changes reach main**: by pull request

## Walking Skeleton

- We build a thin end-to-end slice first: sign-in, browse, reserve, deployed, with one real AI model call. A person approves it before the remaining features are built.

## Testing Posture

- **Methodology**: test-after
- **Methodology evidence**: affirmed at the practices interview (Q3): build a layer, then write and run its tests.
- **Ordering**: Implement each testable layer, then write and run that layer's tests before moving on.
- Unit tests use Vitest; `app/api` line coverage is at least 80%. API handlers are integration-tested against DynamoDB Local in CI.
- Every user journey `J-n` has a Playwright test with an axe check (no serious or critical violations).
- Every agent tool has a promptfoo misuse case (injection, other users' data, unconfirmed RSVP).
- After each staging deploy we run Playwright, k6 (p95 under 800 ms on non-agent routes), OWASP ZAP baseline and promptfoo.

## Guard Policy

<!-- Affirmed by the team. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless project.md or the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

- Merge to `main` deploys to staging through `.github/workflows/deploy.yml`, the only deploy path for the app.
- Production deploys only after all post-deploy tests pass and a required reviewer approves the `production` environment.
- Staging builds and signs the artifact; production deploys that same artifact after `gh attestation verify`.
- A bad production release is undone by the operator re-running the deploy of the last good build by hand. There is no automatic rollback.
- AWS access is through GitHub OIDC only; infrastructure is AWS SAM in `infra/app/template.yaml` with a `Stage` parameter.

## Code Style

- TypeScript strict mode, ESLint and Prettier defaults, no `any` in application code, no plain JavaScript application code.
- Language-idiomatic naming; lint failures block the pull request.
## Forbidden

<!-- Team-specific forbidden patterns -->

## Mandated

<!-- Team-specific mandates -->

## Corrections

<!-- Self-learning loop appends here. -->
