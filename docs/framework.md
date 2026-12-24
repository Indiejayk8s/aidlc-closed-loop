# Framework: BMad Method + AI-DLC + a shared context layer

This repository combines two AI development methods and binds them with one context layer.
Each method does what it is strongest at; the context layer keeps their agents consistent.

## Who does what

| Lifecycle step | Method | Agents / commands | Output |
|---|---|---|---|
| Clarify | BMad | `/bmad-agent-analyst` (Mary), `/bmad-forge-idea`, `/bmad-brainstorming` | Brief, decision to build |
| Plan | BMad | `/bmad-agent-pm` (John), `/bmad-agent-ux-designer` (Sally), `/bmad-agent-architect` (Winston), `/bmad-agent-po` (Sofia) | PRD, UX spec, architecture, initiative, epics, stories in `_bmad-output/` |
| Inception | AI-DLC | `/aidlc mvp Read <prd> ...` → Intent Capture, Requirements Analysis, User Stories, Units Generation, Delivery Planning | Requirements, ADRs, units, plan; each gate = a PR |
| Construction | AI-DLC | Functional/NFR/Infrastructure Design, Code Generation, Build and Test (per unit) | Code, tests, `infra/app/template.yaml` |
| Test + deploy | GitHub Actions | `ci`, `security`, `deploy` | Green checks, staging, human gate, production |
| Operation | AI-DLC | `/aidlc feature` or `/aidlc --phase operation` (observability, performance validation) | Alarms, dashboards, load-test results |
| Closed loop | AWS + GitHub + AI-DLC | Feedback Lambda → `loop-triage` → `/aidlc security-patch` or `/aidlc bugfix` | Fix PR + lesson |
| Learn and adjust | BMad | `/bmad-retrospective`, `/bmad-agent-po` (change mid-flight), `/bmad-project-context` | Verdict, rules, updated context |

Why this split: BMad's planning agents are opinionated about product thinking and story
sizing; AI-DLC brings the full 30-stage lifecycle with verification gates, an audit trail,
and Operation-phase stages for AWS. AI-DLC reads an existing document as its starting point,
so BMad's PRD feeds it directly.

## Hand-offs

1. **Vision → BMad.** `docs/intent/vision.md` is the input. BMad agents also load
   `context/*.md` as standing facts.
2. **BMad → AI-DLC.** Start AI-DLC from the PRD:
   `/aidlc mvp Read _bmad-output/<initiative>/prd.md and docs/intent/vision.md and build what they describe`.
   Use `feature` instead of `mvp` to include the Operation phase.
3. **AI-DLC → GitHub.** At each gate, commit the stage's artifacts on a branch and open a PR
   titled `gate: <stage> - <summary>`; merge when you approve.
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
