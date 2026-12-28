# aidlc-closed-loop

End-to-end AI-Driven Development Lifecycle with a closed loop: a spec (BRD + PRD) →
readiness check → build (AI-DLC, a person approves each gate) → UX, code and security testing → deploy to your cloud with runtime security →
production findings become GitHub issues → fixed through AI-DLC again.

- AI-DLC method and rules load from `.claude/CLAUDE.md` (do not edit that file; project
  rules live in `aidlc/spaces/default/memory/project.md`).
- **Shared context layer:** `context/` is the single source of truth for every agent
  (imported below). Edit it there, then run `python3 scripts/context_sync.py`.
- Product input: a spec, `specs/<name>/BRD.md` + `PRD.md` (templates in `specs/_templates/`).
  Start the build with `/spec-build <name>`; each approved gate becomes a PR via `scripts/gate_pr.sh`.
- The full operator runbook is `docs/runbook.md`.

## Working agreements
- Specs come from people (BRD + PRD). BMad helps write or challenge them (`/bmad-agent-analyst`,
  `/bmad-agent-pm`, `/bmad-review`); AI-DLC turns them into software (`/spec-build`).
- One pull request per AI-DLC approval gate. Never push directly to `main`.
- Never commit secrets. Cloud access is through GitHub OIDC only.
- Closed-loop issues (label `closed-loop`) are fixed with `/aidlc security-patch` or
  `/aidlc bugfix`, then reviewed in the next `/bmad-retrospective`.

<!-- BEGIN context-layer (managed by scripts/context_sync.py) -->
## Shared context layer (read by every agent)
Single source of truth for all BMad, AI-DLC and review agents. Contract: `context/README.md`.

@context/product.md
@context/technical-environment.md
@context/decisions.md
@context/glossary.md
@context/operations.md
@context/lessons.md
<!-- END context-layer -->
