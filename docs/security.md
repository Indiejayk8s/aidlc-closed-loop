# Security model

Security is tested before merge, against the running staging app, and at runtime, and
production findings flow back into the lifecycle.

All of the GitHub controls below are free for a public repository: code scanning,
secret scanning with push protection, dependency review, Dependabot, private
vulnerability reporting and artifact attestations. `scripts/setup-github.sh` turns on the
ones that are settings rather than workflows.

## Before code exists (every spec pull request)
| Control | Tool | Blocks merge on |
|---|---|---|
| Spec readiness | `scripts/spec_check.py` (Spec intake workflow) | Missing sections, untestable or untraceable requirements, agent tools without a declared side effect |
| Spec review | Claude readiness review (optional) | Human judgment: contradictions, agent risks, privacy gaps |

## Before merge (every pull request)
| Control | Tool | Blocks merge on |
|---|---|---|
| Static analysis | CodeQL `security-extended` (JS/TS, Python, Actions) | New alerts (via branch protection) |
| Dependencies | Dependency review + Dependabot | High or critical vulnerabilities |
| Secrets | GitHub push protection (blocks the push), gitleaks, secret scanning, local check in `scripts/gate_pr.sh` | Any detected secret |
| Workflow security | zizmor; every action pinned to a commit SHA, images to a digest (L-002) | Findings in the Security tab (template injection, unpinned actions, credential persistence) |
| Infrastructure as code | Checkov + the add-on's linter | Failed checks (exceptions need a written reason in the template) |
| AI review | Claude Code review (optional) | Human judgment |

## Supply chain (every deploy and weekly)
| Control | Tool | What it gives you |
|---|---|---|
| Build once, verify, deploy | `actions/attest-build-provenance` + `gh attestation verify` | Production deploys only the build staging tested, signed by this repo's deploy workflow |
| Software bill of materials | Syft (`anchore/sbom-action`), SPDX | Every dependency in each build, kept 90 days with the build |
| Repository posture | OpenSSF Scorecard | Score for branch protection, pinning, token permissions; public badge |
| Branch protection | `scripts/setup-github.sh` | PRs only, required checks, no force-push, admins included |

## Against staging (after each deploy)
| Control | Tool | What it covers |
|---|---|---|
| Dynamic scan | OWASP ZAP baseline | Headers, cookies, common web issues |
| AI agent abuse | promptfoo (`tests/ai-security`) | Prompt injection, system prompt leakage, other users' data, unconfirmed actions, harmful requests |
| UX + headers | Playwright + axe | Accessibility, HSTS, CSP, nosniff |

## Runtime (production)
A web application firewall with managed rules and a rate limit; API throttling; least-privilege
identities; an audit log of cloud actions; threat detection; encryption at rest; TLS only;
alarms on the `aidlc-closed-loop-` prefix; a budget alert. The cloud add-on (`clouds/`) says
which services provide each.

## AI-specific design rules (OWASP Top 10 for LLM Applications)
Applies when your app has an AI agent.
- All user and stored text is untrusted model input.
- Tools are validated and authorized against the caller server-side; model output is never
  trusted on its own.
- Any tool that changes data needs explicit user confirmation (limits excessive agency).
- A bounded agent loop and per-user throttling (limits cost abuse).
- Closed-loop issue bodies are treated as untrusted data by the triage agent.

## Pipeline identity and secrets
- GitHub → cloud: OIDC only, trusting only this repository's `main` branch and environments.
- Closed loop → GitHub: a fine-grained token limited to Issues on this repository, kept in the
  cloud's secret store.
- Claude Code GitHub Action: token in GitHub secrets; triage only runs on issues opened by
  the repository owner's account, so outsiders can't trigger it on a public repository.

## Accepted exceptions
Each cloud add-on records its cost trade-offs as scanner skip comments beside the resource.
Tighten them for production workloads.
