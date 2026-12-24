# aidlc-closed-loop

End-to-end AI-Driven Development Lifecycle with a closed loop: requirements (BMad Method)
→ build (AI-DLC) → UX, code and security testing → deploy to AWS with runtime security →
production findings become GitHub issues → fixed through AI-DLC again.

- AI-DLC method and rules load from `.claude/CLAUDE.md` (do not edit that file; project
  rules live in `aidlc/spaces/default/memory/project.md`).
- **Shared context layer:** `context/` is the single source of truth for every agent
  (imported below). Edit it there, then run `python3 scripts/context_sync.py`.
- Product input: `docs/intent/vision.md`. Planning output from BMad: `_bmad-output/`.
- The full operator runbook is `docs/runbook.md`.

## Working agreements
- Plan with BMad (`/bmad-agent-analyst`, `/bmad-agent-pm`, `/bmad-agent-ux-designer`,
  `/bmad-agent-architect`, `/bmad-agent-po`), build with AI-DLC (`/aidlc ...`).
- One pull request per AI-DLC approval gate. Never push directly to `main`.
- Never commit secrets. AWS access is through GitHub OIDC only.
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
