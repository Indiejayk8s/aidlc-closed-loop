# Discovered Rules

Source: `aidlc/spaces/default/memory/project.md`, copied verbatim. The interview added no new hard constraint.

## Mandated

- ALWAYS read the shared context layer (`context/*.md`, copied into aidlc-shared knowledge) before producing a stage artifact, and update the matching `context/` file in the same pull request when a decision, term, standard, operation or lesson changes (affirmed 2026-12-24)
- ALWAYS name CloudWatch alarms with the prefix `aidlc-closed-loop-` so the closed loop picks them up (affirmed 2026-12-24)
- ALWAYS attach an AWS WAF web ACL with AWS managed rules and a rate-based rule to the CloudFront distribution (affirmed 2026-12-24)
- ALWAYS validate and authorize agent tool calls server-side against the caller's identity (affirmed 2026-12-24)
- ALWAYS require explicit user confirmation before the agent changes an RSVP (affirmed 2026-12-24)

## Forbidden

- NEVER edit the generated copies in `aidlc/spaces/default/knowledge/aidlc-shared/`; edit `context/` and run `scripts/context_sync.py` (affirmed 2026-12-24)
- NEVER commit secrets, AWS keys or tokens; use GitHub OIDC and Parameter Store SecureString (affirmed 2026-12-24)
- NEVER use EC2, RDS, NAT gateways or Secrets Manager in this project (cost) (affirmed 2026-12-24)
- NEVER let the agent read or change another user's RSVPs (affirmed 2026-12-24)
