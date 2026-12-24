# Framework: BMad Method + AI-DLC + a shared context layer

This repository combines two AI development methods and binds them with one context layer.
Each method does what it is strongest at; the context layer keeps their agents consistent.

## Who does what

| Lifecycle step | Method | Agents / commands | Output |
|---|---|---|---|
| Specify | People, helped by BMad | Write `specs/<name>/BRD.md` + `PRD.md`; challenge them with `/bmad-agent-analyst` (Mary) or `/bmad-agent-pm` (John) | A spec PR |
| Readiness | GitHub Actions | `spec-intake` → `scripts/spec_check.py` (+ optional Claude review) | Pass/fail report on the PR |
| Inception | AI-DLC | `/spec-build <name>` → Intent Capture, Requirements Analysis, User Stories, Units Generation, Delivery Planning | Requirements, ADRs, units, plan; each approved gate = a PR |
| Construction | AI-DLC | Functional/NFR/Infrastructure Design, Code Generation, Build and Test (per unit) | Code, tests, `infra/app/template.yaml` |
| Test + deploy | GitHub Actions | `ci`, `security`, `deploy` | Green checks, staging, human gate, production |
| Operation | AI-DLC | `/aidlc feature` or `/aidlc --phase operation` (observability, performance validation) | Alarms, dashboards, load-test results |
| Closed loop | AWS + GitHub + AI-DLC | Feedback Lambda → `loop-triage` → `/aidlc security-patch` or `/aidlc bugfix` | Fix PR + lesson |
| Learn and adjust | BMad | `/bmad-retrospective`, `/bmad-agent-po` (change mid-flight), `/bmad-project-context` | Verdict, rules, updated context |

Why this split: BMad's planning agents are opinionated about product thinking and story
sizing, so they help people write and challenge the spec; AI-DLC brings the full 30-stage
lifecycle with verification gates, an audit trail, and Operation-phase stages for AWS, and
reads the spec as its starting point. The spec is the contract between the two: people own
it, a deterministic check guards it, and AI-DLC traces every artifact back to its IDs.

## Hand-offs

1. **People → spec.** A BRD and PRD from `specs/_templates/` arrive by pull request; the
   Spec intake check must pass. BMad agents can help write them and load `context/*.md`.
2. **Spec → AI-DLC.** `/spec-build <name>` re-checks the spec, loads the context layer and
   starts AI-DLC from it (scope `mvp`, or `feature` to include the Operation phase).
3. **AI-DLC → GitHub.** A person approves each gate in Claude Code; `scripts/gate_pr.sh`
   opens `gate: <stage> - <summary>`, which auto-merges once the required checks pass.
   AI-DLC refuses automated approvals by design, so its audit proves who approved.
4. **Production → AI-DLC.** Findings open `closed-loop` issues; fix with
   `/aidlc security-patch Fix #N: ...` or `/aidlc bugfix Fix #N: ...`.
5. **Everything → context.** Any changed decision, term, standard, operation or lesson
   updates `context/` in the same PR; run `python3 scripts/context_sync.py`.

## The context layer is the contract

See [`context/README.md`](../context/README.md). In short: one folder, read by every agent
through the mechanism its tool supports, updated only through pull requests, and checked
for drift in CI. AI-DLC's own rules (`aidlc/spaces/default/memory/project.md`) hold the few
hard rules that must never be broken; BMad's `_bmad/custom/rules.toml` attaches the context
to every BMad agent and workflow.

## Updating the frameworks

- AI-DLC: `aidlc update`, then `aidlc config --harness claude` (keeps project rules and knowledge).
- BMad: `npx bmad-method update`, then `python3 scripts/context_sync.py` (regenerates the
  BMad rule for any new skills).
