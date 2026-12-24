# Specs: the pipeline's input

Each folder here is one spec, the only thing the pipeline builds from:

| File | Answers | Written by |
|---|---|---|
| `BRD.md` | Why: problem, business objectives `BO-n` with numeric measures, scope, constraints, risks | Business owner |
| `PRD.md` | What: roles, journeys `J-n`, requirements `FR-n` with Given/When/Then criteria, `NFR-n` with numeric targets, AI agent tools | Product owner |

Technology is **not** chosen here: `context/technical-environment.md` fixes the stack,
services and security rules for every spec.

## Add a spec

```bash
git switch -c spec/my-product
cp -r specs/_templates specs/my-product
# write BRD.md and PRD.md, then:
python3 scripts/spec_check.py specs/my-product
git add specs/my-product && git commit -m "spec: my-product" && git push -u origin spec/my-product
gh pr create --fill
```

The **Spec intake** workflow posts the readiness report on the pull request and blocks the
merge until the spec has no errors. After the merge, build it in Claude Code:

```text
/spec-build my-product
```

## What the readiness check enforces

- All template sections present and filled; no `TBD`, `TODO` or placeholder left
- Every objective `BO-n` has a `Measure:` with a number; every success metric has a number
- Every requirement `FR-n` traces to an existing `BO-n`, has a priority and at least one
  Given/When/Then acceptance criterion
- Every `NFR-n` has a numeric `Target:`
- At least one user journey `J-n` (each becomes a Playwright test with an axe check)
- Every AI agent tool says `read-only` or `requires confirmation`
- Warnings (do not block): unresolved open questions, objectives no requirement covers,
  vague words such as "fast" or "intuitive" without a number

## Specs here

- [`event-concierge/`](event-concierge/): sample spec, a meetup app with an AI concierge
  agent. Use it to run the whole pipeline once before writing your own.
