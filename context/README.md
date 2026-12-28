# Context layer

**One shared context for every agent in the pipeline.** AI-DLC only works well end to end
when the agent that writes requirements, the one that designs, the one that codes, the one
that reviews a pull request and the one that triages a production finding all reason from
the same facts. This folder is those facts. It is the single source of truth.

## Files

| File | What it holds | Who updates it |
|---|---|---|
| `product.md` | What we build, for whom, MVP scope, non-goals, open questions | BMad PM / PO after planning; AI-DLC Intent Capture and Requirements Analysis |
| `technical-environment.md` | Stack, allowed services, architecture, security and testing standards | Architect (BMad Winston / AI-DLC architect), by ADR |
| `decisions.md` | Log of accepted decisions (ADR summaries) that must not be re-asked | Whoever accepts an ADR at an AI-DLC gate |
| `glossary.md` | Domain and pipeline terms with one meaning each | Anyone, when a term is introduced |
| `operations.md` | Environments, SLOs, alarms, runtime security, closed-loop routing | AI-DLC Operation stages; closed-loop fixes |
| `lessons.md` | Rules learned from retrospectives and production findings | BMad retrospective; every closed-loop fix |

## Contract (every agent, every stage)

1. **Read before acting.** Load the files relevant to the task before producing an artifact.
2. **Context beats memory.** If a request, a document or a model's prior knowledge conflicts
   with this folder, this folder wins; raise the conflict instead of silently diverging.
3. **Update in the same pull request.** A change that alters a decision, standard, term,
   operation or lesson updates the matching file here in the same PR.
4. **Never edit the copies.** Run `python3 scripts/context_sync.py` after editing; CI fails
   if any copy drifts (`--check`).
5. **No secrets, no personal data** in context files; they are loaded into every session.

## How each agent receives it

| Agent / tool | Mechanism | Maintained by |
|---|---|---|
| Claude Code sessions, incl. BMad and AI-DLC agents and their sub-agents | `@context/...` imports in the managed block of root `CLAUDE.md` | `scripts/context_sync.py` |
| AI-DLC stages (all 5 phases) | Copies in `aidlc/spaces/default/knowledge/aidlc-shared/` (read by every stage) | `scripts/context_sync.py` |
| BMad agents and workflows | `persistent_facts = ["file:context/*.md"]` in `_bmad/custom/rules.toml` | committed config |
| Claude Code GitHub Action (PR review, closed-loop triage) | Loads root `CLAUDE.md` on checkout, so the same imports | `scripts/context_sync.py` |
| Other agents (Copilot, Codex, Cursor, opencode) | Managed block in root `AGENTS.md` | `scripts/context_sync.py` |
| Closed-loop feedback function | Issue body points triage to `operations.md` routing | the cloud add-on (`clouds/`) |

## The loop closes through this folder

Production finding → GitHub issue → `/aidlc security-patch` or `/aidlc bugfix` → the fix PR
adds the lesson to `lessons.md` (and any changed alarm or runbook to `operations.md`) →
every agent reads it on its next run. BMad's `/bmad-retrospective` does the same at the end
of each epic.
