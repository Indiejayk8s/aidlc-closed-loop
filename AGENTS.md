# AGENTS.md

Instructions for any AI coding agent working in this repository. Claude Code users: see
`CLAUDE.md` (same context, plus the AI-DLC method). Plan with BMad, build with AI-DLC, one pull
request per approval gate, never commit secrets.

<!-- BEGIN context-layer (managed by scripts/context_sync.py) -->
## Shared context layer
Every agent must read these files before acting; they are the single source of truth
for this repository (contract: `context/README.md`). Update them in the same change
when a decision, standard, term, operation or lesson changes.

- [`context/product.md`](context/product.md)
- [`context/technical-environment.md`](context/technical-environment.md)
- [`context/decisions.md`](context/decisions.md)
- [`context/glossary.md`](context/glossary.md)
- [`context/operations.md`](context/operations.md)
- [`context/lessons.md`](context/lessons.md)
<!-- END context-layer -->
