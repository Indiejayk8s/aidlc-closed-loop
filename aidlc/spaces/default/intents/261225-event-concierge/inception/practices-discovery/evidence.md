# Evidence

## Sources Inspected

- `memory/org.md` (suggested defaults), `memory/project.md` (affirmed project facts), `memory/team.md` (empty).
- `context/*.md`, mainly `technical-environment.md`, `operations.md`, `decisions.md` (D-002, D-005, D-007, D-008, D-009).
- `.github/workflows/` (ci, security, spec-intake, deploy, claude-review, loop-triage), `scripts/gate_pr.sh`, `scripts/setup-github.sh`.
- `aidlc-state.md` (scope mvp, greenfield, collaborators off), `.claude/scopes/aidlc-mvp.md` (`skeleton: on`), `ideation/scope-definition/` (thin slice first).
- `practices-discovery-questions.md` (completed interview).
- No `app/` code and no linter or formatter configuration exist yet.
- Participants: the pipeline-deploy lead only (collaborators off).

## Findings by Area

| Area | Outcome | Basis |
|---|---|---|
| Way of Working | Pull requests only; gate PRs use merge commits, unit work is squash-merged | Q1; project.md; D-007; gate_pr.sh |
| Walking Skeleton | Thin end-to-end slice first | Q2; mvp scope `skeleton: on`; scope-definition |
| Testing Posture | Test-after, layer by layer | Q3; project.md; technical-environment.md |
| Deployment | Merge deploys staging, production needs approval, manual rollback | Q4; project.md; D-002, D-008; deploy.yml |
| Code Style | TypeScript strict, ESLint and Prettier defaults, no `any` | Q5; project.md |

## Interview Decisions

All five questions were answered A, and the consolidated summary was confirmed ("Looks correct").

1. Changes reach `main` by pull request only; approval PRs use merge commits and unit work is squash-merged.
2. Build a thin end-to-end slice first: sign-in, browse, reserve, deployed, with one real AI model call.
3. Tests are written and run after each layer.
4. A bad production release is undone by the operator re-running the deploy of the last good build by hand.
5. Code style: TypeScript strict, ESLint and Prettier defaults, no `any`.

## Unresolved

1. Web app publishing: `deploy.yml` does not build or publish `app/web`. It builds and attests only the SAM output, so the SPA would not reach S3 and is outside the signed artifact.
2. Rollback procedure: none is written yet. `deploy.yml` has no input for choosing an earlier build, so the steps to redeploy the last good one must be defined and tried. The Operation stages are skipped in this scope, so this needs an owner in Construction. CloudFormation's own rollback covers only a failed stack update.
3. Pinning (L-002): `deploy.yml` runs `promptfoo@latest`, `ghcr.io/zaproxy/zaproxy:stable` and `grafana/k6` without pinned versions or digests.
4. Coverage floor: stated for `app/api` only; none is set for `app/web`.
5. Gate enforcement: not verified that `scripts/setup-github.sh` has been applied. The lead draft noted that its required checks omit the zizmor `workflows` job.
