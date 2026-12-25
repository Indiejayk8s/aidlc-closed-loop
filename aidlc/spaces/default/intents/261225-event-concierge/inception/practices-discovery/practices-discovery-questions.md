# Practices Discovery Questions: Event Concierge

Suggested answers come from the project rules, the shared context and the lead draft.

## Q1. [release engineer] Way of working

How should changes reach `main`? A squash merge combines a branch's commits into one.

A. Pull requests only; approval pull requests use merge commits, unit work is squash-merged (Recommended)
B. Pull requests only; squash-merge everything
C. Direct pushes to `main`
D. Not yet defined
X. Other (please specify)

[Answer]: A

## Q2. [release engineer] Thin slice first

Build a thin end-to-end slice first? A walking skeleton is a minimal version that runs the whole way through, built first to prove the pieces connect before the real features go in.

A. Yes: sign-in, browse, reserve, deployed, with one real AI model call (Recommended)
B. No: build the features in order without it
C. Not yet defined
X. Other (please specify)

[Answer]: A

## Q3. [quality] Testing order

When are tests written?

A. After each layer: build a layer, then write and run its tests (Recommended)
B. Test first: write a failing test before the code
C. Behaviour scenarios first, unit tests after the code
D. Not yet defined
X. Other (please specify)

[Answer]: A

## Q4. [release engineer] Deployment and rollback

Merging deploys staging; production waits for your approval. What should undo a bad production release?

A. Re-run the deploy of the last good build, by hand (Recommended)
B. Automatic rollback when alarms fire after a deploy
C. Fix forward with a new pull request only
D. Not yet defined
X. Other (please specify)

[Answer]: A

## Q5. [developer] Code style

A. TypeScript strict, ESLint and Prettier defaults, no `any` (Recommended)
B. The same, with stricter lint rules
C. Not yet defined
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
