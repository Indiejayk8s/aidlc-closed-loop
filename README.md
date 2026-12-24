# aidlc-closed-loop

An end-to-end **AI-Driven Development Lifecycle** pipeline with a closed loop, built on
Claude Code:

**requirements → build → UX, code and security testing → deploy to AWS with runtime
security → production findings become issues → fixed through the lifecycle again**

…with one rule that makes it work: **every agent shares the same context layer.**

```mermaid
flowchart TD
    C[("context/<br/>shared context layer")]
    V[docs/intent/vision.md] --> P
    P["Plan - BMad Method<br/>analyst · PM · UX · architect · PO"] --> I
    I["Inception - AI-DLC<br/>requirements · ADRs · units · gates as PRs"] --> B
    B["Construction - AI-DLC<br/>code + tests per unit"] --> T
    T["Test - GitHub Actions<br/>unit · CodeQL · gitleaks · Checkov · deps"] --> S
    S["Staging on AWS<br/>Playwright + axe · k6 · OWASP ZAP · promptfoo"] --> G{Human gate}
    G --> R["Production<br/>WAF · throttling · CloudTrail · GuardDuty · alarms"]
    R -- "alarm / finding" --> F["Feedback Lambda<br/>GitHub issue: closed-loop"]
    F --> X["Triage + fix<br/>/aidlc security-patch · /aidlc bugfix"]
    X --> T
    X -- "lesson" --> C
    L["Retrospective - BMad"] -- "rules" --> C
    C -.-> P & I & B & X & L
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
| `docs/intent/vision.md` | The app to build: *Event Concierge*, events + RSVPs + an AI concierge agent |
| `.claude/` | AI-DLC 2.12 (14 agents, 30-stage lifecycle) and BMad Method 7.3 skills for Claude Code |
| `aidlc/` | AI-DLC workspace: rules, knowledge, intents and audit trail |
| `_bmad/custom/` | BMad team customization (shared context rule) |
| `.github/workflows/` | `ci`, `security`, `deploy`, `claude-review`, `loop-triage` |
| `infra/bootstrap/` | GitHub OIDC deploy role, CloudTrail, monthly budget alert |
| `infra/closed-loop/` | EventBridge rules + feedback Lambda that turn findings into GitHub issues |
| `ops/feedback/` | Feedback Lambda code and unit tests |
| `tests/` | Playwright + axe (UX), k6 (performance), promptfoo (AI agent security) |
| `scripts/` | Context sync, AWS bootstrap, closed-loop deploy |

The application itself (`app/web`, `app/api`, `infra/app`) is **not** checked in: Claude
Code builds it through BMad and AI-DLC from the vision, which is the point of the pipeline.

## Testing and security at each step

| Stage | Checks |
|---|---|
| Every PR | Context-layer sync, lint, type-check, unit + integration tests with coverage, `cfn-lint` |
| Every PR (security) | CodeQL (JS/TS, Python, Actions), dependency review, gitleaks, Checkov |
| Optional AI review | Claude Code reviews each PR using the same context layer |
| Staging | Playwright journeys + axe accessibility, k6 smoke, OWASP ZAP baseline, promptfoo tests for prompt injection, data leakage and excessive agency |
| Production (runtime) | AWS WAF managed rules + rate limit, API throttling, least-privilege IAM, CloudTrail, GuardDuty (Paid plan), CloudWatch alarms |
| Closed loop | Alarm or finding → GitHub issue (deduplicated) → Claude triage → AI-DLC fix → lesson into `context/` |

## Get started

See **[docs/runbook.md](docs/runbook.md)** for the full sequence. In short:

```bash
# 1. Tools: Claude Code, AI-DLC, Node 22+, uv, AWS CLI, SAM CLI, GitHub CLI
curl -fsSL https://claude.ai/install.sh | bash
curl -fsSL https://github.com/awslabs/aidlc-workflows/releases/latest/download/install.sh -o /tmp/aidlc-install.sh
less /tmp/aidlc-install.sh && sh /tmp/aidlc-install.sh

# 2. AWS (once): OIDC deploy role + budget, then the closed-loop stack
scripts/bootstrap-aws.sh <github-user> <email>
scripts/deploy-closed-loop.sh <github-user>

# 3. In Claude Code, in this repo
claude
/aidlc --doctor
bmad setup                       # once
/bmad-agent-pm  ...              # plan from docs/intent/vision.md
/aidlc mvp Read _bmad-output/<prd>.md and docs/intent/vision.md and build what they describe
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
