# BRD: <product name>

<!--
Business Requirements Document: the WHY. Copy this file to specs/<spec-name>/BRD.md.
Write for business readers; no architecture or technology here (that comes from AI-DLC).
`python3 scripts/spec_check.py specs/<spec-name>` must pass before /spec-build starts.
Rules the check enforces:
  - every section below exists and is not empty, and no <placeholder>, TBD or TODO is left
  - each objective is `### BO-n: title` with a `Measure:` line that contains a number
  - every success metric contains a number
  - Scope has `### In scope` and `### Out of scope`
  - unresolved open questions are written `- [ ] question` (warning, not error);
    resolved ones `- [x] question: answer`
-->

**Owner:** <name, role> · **Status:** Draft | Approved · **Version:** 0.1 · **Date:** <yyyy-mm-dd>

## Problem Statement

<Who has the problem, what it costs them today, and why it matters now. 3 to 6 sentences.>

## Business Objectives

### BO-1: <objective>
<One or two sentences on the outcome the business wants.>
Measure: <how it is measured, with a number and a time window, e.g. "under 1 minute, median, first 30 days">

### BO-2: <objective>
<...>
Measure: <...>

## Stakeholders

| Role | Who | Interest | Decides |
|---|---|---|---|
| Sponsor | <name or role> | <what they need> | Budget, go/no-go |
| <role> | <...> | <...> | <...> |

## Scope

### In scope
- <capability, in business words>

### Out of scope
- <what this release will not do>

## Success Metrics

- <metric with a number, e.g. "80% of members who start a chat complete an RSVP">

## Constraints

- <budget, regulation, deadline, platform or data constraints>

## Assumptions

- <what we believe is true but have not proven>

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| <risk> | Low/Med/High | Low/Med/High | <mitigation> |

## Open Questions

- [ ] <question that must be answered before or during Inception>
- [x] <answered question>: <answer>
