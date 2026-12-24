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
| Infrastructure as code | Checkov + cfn-lint | Failed checks (exceptions need a written reason in the template) |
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
AWS WAF with AWS managed rule groups and a rate-based rule; API Gateway throttling;
least-privilege IAM per function; CloudTrail in all regions with log validation; GuardDuty
on Paid plan accounts; encryption at rest; TLS only; CloudWatch alarms on the
`aidlc-closed-loop-` prefix; monthly budget alert.

## AI-specific design rules (OWASP Top 10 for LLM Applications)
- All user and event text is untrusted model input.
- Tools are validated (Zod) and authorized against the caller server-side; model output is
  never trusted on its own.
- `manage_rsvp` needs explicit user confirmation (limits excessive agency).
- Bounded agent loop (5 tool turns, 30 s) and per-user throttling (limits cost abuse).
- Closed-loop issue bodies come from AWS and are treated as untrusted data by the triage agent.

## Pipeline identity and secrets
- GitHub → AWS: OIDC only; the deploy role trusts only this repo's `main` branch and the
  `staging` / `production` environments.
- Feedback Lambda → GitHub: fine-grained token limited to Issues on this repo, stored as an
  SSM SecureString.
- Claude Code GitHub Action: token in GitHub secrets; triage only runs on issues opened by
  the repo owner's account, so outsiders can't trigger it on a public repo.

## Accepted exceptions (cost trade-offs, see Checkov skip comments)
Lambda outside a VPC (would need a NAT gateway), SSE-S3 / SSE-SQS instead of KMS customer
keys, no access logging on the trail bucket, broad service-level actions on the deploy role
(scoped by OIDC trust and role-name prefixes). Tighten these for production workloads.
