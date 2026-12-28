<!-- GENERATED from context/decisions.md by scripts/context_sync.py. Do not edit here; edit context/decisions.md and re-run the script. -->

# Decision log

> Accepted decisions that agents must not re-ask or contradict. One line each, newest first,
> with a link to the full ADR (AI-DLC writes ADRs under `aidlc/spaces/default/intents/`).
> Format: `- D-NNN (YYYY-MM-DD): decision. Why. [ADR link]`
>
> The entries below come with the framework. Change them if your project needs something else.

- D-008 (2026-12-27): The closed loop must tell the operator when it fails itself. A broken loop would otherwise tell nobody.
- D-007 (2026-12-27): Build once, deploy everywhere. Staging builds, signs (SLSA provenance) and keeps an SBOM; production deploys that artifact only after `gh attestation verify`. Proves production runs exactly what staging tested.
- D-006 (2026-12-27): Use the free GitHub security features for public repos (code scanning, secret scanning with push protection, dependency review, Dependabot, private vulnerability reporting) plus zizmor and OpenSSF Scorecard; `scripts/setup-github.sh` applies the settings and branch protection.
- D-005 (2026-12-27): Spec-driven pipeline. Input is `specs/<name>/BRD.md` + `PRD.md` from `specs/_templates/`, merged through a PR that passes `scripts/spec_check.py`; `/spec-build <name>` starts AI-DLC from them. A person approves every AI-DLC gate in Claude Code; `scripts/gate_pr.sh` turns each approval into a `gate:` PR that auto-merges when required checks pass.
- D-004 (2026-12-27): One shared context layer in `context/`, synced to every agent by `scripts/context_sync.py`. AI-DLC works end to end only when all agents share the same facts.
- D-003 (2026-12-27): Closed loop: a production finding becomes a GitHub issue (label `closed-loop`), fixed through `/aidlc security-patch` or `/aidlc bugfix`. Never auto-merge.
- D-002 (2026-12-27): GitHub Actions deploys with short-lived identity (OIDC) only; staging first, production behind a required reviewer. No stored cloud keys.
- D-001 (2026-12-27): The core is cloud-neutral. Each project picks one cloud add-on in `clouds/`, preferring managed, pay-per-use services to keep cost low.
