## AI-DLC gate

- **Stage / phase:** <!-- e.g. Inception > Requirements Analysis, or Construction > unit 2 Code Generation -->
- **Intent:** <!-- link to aidlc/spaces/default/intents/<intent>/ -->
- **Fixes closed-loop issue:** <!-- #123, if this came from production -->

## What changed and why

## Evidence
- [ ] AI-DLC stage artifacts committed (requirements, design, ADRs or code + tests)
- [ ] CI and Security workflows green
- [ ] UX: Playwright + axe pass (after staging deploy)
- [ ] Security: no new CodeQL / Checkov / ZAP / promptfoo findings
- [ ] Context layer: updated the matching `context/` file if a decision, term, standard, operation or lesson changed, and ran `python3 scripts/context_sync.py`
- [ ] Closed-loop fix: added the lesson to `context/lessons.md`
- [ ] I reviewed the AI-generated changes and approve this gate
