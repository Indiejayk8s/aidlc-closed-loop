# aidlc-closed-loop

A reusable framework for any project: copy it, write your own spec, and build. It contains no
application; yours is built from your spec.

An end-to-end **AI-Driven Development Lifecycle** pipeline with a closed loop, built on
Claude Code:

**push a BRD and a PRD → spec check → AI-DLC builds it (you approve each gate) → UX, code
and security testing → deploy to your cloud with runtime security → production findings become
issues → fixed through the lifecycle again**

…with one rule that makes it work: **every agent shares the same context layer.**

```mermaid
flowchart TD
    C[("context/<br/>shared context layer")]
    M["BMad (optional)<br/>write or challenge the spec"] -.-> V
    V["specs/name/BRD.md + PRD.md<br/>pull request"] --> K["Spec intake<br/>readiness check · optional AI review"]
    K --> I["Inception - AI-DLC<br/>requirements · stories · ADRs · units<br/>you approve each gate → gate PR"]
    I --> B
    B["Construction - AI-DLC<br/>code + tests per unit"] --> T
    T["Test - GitHub Actions<br/>unit · CodeQL · gitleaks · Checkov · deps"] --> S
    S["Staging on your cloud<br/>signed build + SBOM<br/>Playwright + axe · k6 · OWASP ZAP · promptfoo"] --> G{Human gate}
    G --> R["Production (same verified build)<br/>firewall · throttling · audit log · alarms"]
    R -- "alarm / finding" --> F["Feedback function<br/>GitHub issue: closed-loop"]
    F --> X["Triage + fix<br/>/aidlc security-patch · /aidlc bugfix"]
    X --> T
    X -- "lesson" --> C
    L["Retrospective - BMad"] -- "rules" --> C
    C -.-> M & K & I & B & X & L
```

## Why a shared context layer

AI-DLC hands work from agent to agent: an analyst, a PM, an architect, developers,
reviewers, an operations agent, a triage agent. If each one works from its own picture of
the product, the stack and the past decisions, the hand-offs drift. Here, `context/` is the
single source of truth, and a sync script delivers it to every agent:

| Agent | Receives `context/` through |
|---|---|
| BMad agents and workflows (in Claude Code) | `_bmad/custom/rules.toml` persistent facts + `CLAUDE.md` imports |
| AI-DLC agents, all 5 phases | Synced copies in `aidlc/spaces/default/knowledge/aidlc-shared/` + `CLAUDE.md` imports |
| Claude Code GitHub Action (PR review, closed-loop triage) | `CLAUDE.md` imports on checkout |
| Copilot, Codex, Cursor, opencode | Managed block in `AGENTS.md` |

`python3 scripts/context_sync.py --check` runs in CI and fails if any copy drifts. Fixes from
production and retrospectives write lessons back into `context/lessons.md`, so the loop
improves every agent, not just the code. Details: [`context/README.md`](context/README.md).

## What's in the repo

| Path | Purpose |
|---|---|
| `context/` | **Shared context layer** (product, technical environment, decisions, glossary, operations, lessons) |
| `specs/` | **Pipeline input.** `_templates/` (BRD, PRD); add yours as `specs/<name>/` |
| `.claude/` | AI-DLC 2.12 (14 agents, 30-stage lifecycle) and BMad Method 7.3 skills for Claude Code |
| `aidlc/` | AI-DLC workspace: rules, knowledge, intents and audit trail |
| `_bmad/custom/` | BMad team customization (shared context rule) |
| `.claude/commands/spec-build.md` | `/spec-build <name>`: checks a spec and starts AI-DLC from it |
| `.github/workflows/` | `spec-intake`, `ci`, `security`, `scorecard`, `deploy`, `claude-review`, `loop-triage` |
| `clouds/` | Cloud add-ons: pipeline, infrastructure, closed loop and runbook for the cloud you pick |
| `tests/` | Playwright + axe (UX), k6 (performance), promptfoo (AI agent security) |
| `scripts/` | Spec check, gate PRs, GitHub setup, context sync, cloud selection |

The application itself (`app/`, `infra/app/`) is **not** checked in: Claude Code builds it
through AI-DLC from the spec, which is the point of the pipeline.

## Choose your cloud

The core is not tied to a cloud. `scripts/use-cloud.sh <name>` installs the add-on for the one
you pick.

| Add-on | State |
|---|---|
| `aws` | Included |
| Any other | Add it under `clouds/<name>/`, following [clouds/README.md](clouds/README.md) |

The AI-DLC engine this builds on ships an AWS platform agent and optional AWS tool servers;
they do nothing unless you have AWS credentials.

## How a spec becomes software

1. **You** copy `specs/_templates/` to `specs/<name>/`, write the BRD and PRD and open a PR.
2. **Spec intake** checks it: every requirement traces to a business objective and has
   Given/When/Then criteria, every NFR has a number, every agent tool declares its side
   effect. Optional: a Claude readiness review comments on the PR. Merge when it is green.
3. **You** run `/spec-build <name>` in Claude Code. AI-DLC turns the spec into requirements,
   stories, architecture and units, then code and tests. **You approve each gate in the
   chat**; each approval becomes a `gate:` PR that merges itself when the checks pass.
4. **Merging** deploys to staging, where the UX, performance, DAST and AI-agent tests run.
   **You approve production**, which deploys the exact signed build staging tested.
5. **Production findings** open `closed-loop` issues; **you** approve the AI-DLC fix.

AI-DLC never accepts an automated approval, so the audit trail proves a person approved
each step. Everything between those decisions runs by itself.

## Testing and security at each step

| Stage | Checks |
|---|---|
| Spec PRs | Readiness check (`scripts/spec_check.py`), optional Claude readiness review |
| Every PR | Context-layer sync, lint, type-check, unit + integration tests with coverage, `cfn-lint` |
| Every PR (security) | CodeQL (JS/TS, Python, Actions), dependency review, gitleaks, Checkov, zizmor; GitHub push protection on every push |
| Supply chain | Signed build provenance + SBOM, production verifies before deploy, OpenSSF Scorecard |
| Optional AI review | Claude Code reviews each PR using the same context layer |
| Staging | Playwright journeys + axe accessibility, k6 smoke, OWASP ZAP baseline, promptfoo tests for prompt injection, data leakage and excessive agency |
| Production (runtime) | Firewall with managed rules + rate limit, API throttling, least-privilege identities, audit log, threat detection, alarms (the add-on names the services) |
| Closed loop | Alarm or finding → GitHub issue (deduplicated, basic facts only) → Claude triage → AI-DLC fix → lesson into `context/`; you are emailed if the loop itself fails |

## Get started

First make it yours:

1. Create a new repository from this one, keeping the name `aidlc-closed-loop` (the scripts and
   AWS templates use it).
2. Put your GitHub handle in `.github/CODEOWNERS` and your name in `LICENSE`.
3. Choose your cloud: `scripts/use-cloud.sh aws`.
4. Fill in `context/`, then run `python3 scripts/context_sync.py`.
5. Adapt the starter tests in `tests/` to your app.

See **[docs/runbook.md](docs/runbook.md)** for the full sequence. In short:

```bash
# 1. Tools: Claude Code, AI-DLC, Node 22+, uv, GitHub CLI, plus your cloud's CLI
curl -fsSL https://claude.ai/install.sh | bash
curl -fsSL https://github.com/awslabs/aidlc-workflows/releases/latest/download/install.sh -o /tmp/aidlc-install.sh
less /tmp/aidlc-install.sh && sh /tmp/aidlc-install.sh

# 2. GitHub (once): branch protection, environments, free GHAS features
scripts/setup-github.sh

# 3. Cloud (once): install the add-on, then follow docs/cloud-runbook.md
scripts/use-cloud.sh aws

# 4. In Claude Code, in this repo
claude
/aidlc --doctor                  # approve the hooks, restart Claude Code
/spec-build <name>               # your spec under specs/
```

## Framework and credits

How the pieces fit together: [docs/framework.md](docs/framework.md). Security model:
[docs/security.md](docs/security.md).

- **[AI-DLC Workflows](https://github.com/awslabs/aidlc-workflows)** by AWS (MIT No Attribution):
  the lifecycle engine, agents and gates.
- **[BMad Method](https://github.com/bmad-code-org/BMAD-METHOD)** by BMad Code, LLC (MIT):
  planning, retrospective and project-context agents. This project uses BMad Method; it is
  not affiliated with or endorsed by BMad Code, LLC. BMad and BMad Method are trademarks of
  BMad Code, LLC.
- **[Claude Code](https://code.claude.com)** by Anthropic: the agent harness.

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Original work in this repository is
under the [MIT License](LICENSE).
