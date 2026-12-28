# PRD: <product name>

<!--
Product Requirements Document: the WHAT. Copy this file to specs/<spec-name>/PRD.md.
It describes behaviour, not implementation. AI-DLC Inception turns it into requirements,
stories, architecture and units; the shared context layer (context/*.md) already fixes the
technology, so do not choose frameworks or cloud services here.
Rules the check enforces:
  - every section below exists and is not empty, and no <placeholder>, TBD or TODO is left
  - each functional requirement is `### FR-n: title` with
      `Traces to: BO-n` (must exist in the BRD), `Priority: Must|Should|Could`, and
      at least one acceptance criterion written on one line as Given ..., when ..., then ...
  - each non-functional requirement is `### NFR-n: title` with a `Target:` that has a number
  - each user journey is `### J-n: title` (each becomes a Playwright test with an axe check)
  - optional `## AI Agent`: every tool is a bullet starting with `tool_name` in backticks
    that says `read-only` or `requires confirmation`
  - words like fast, easy, intuitive, robust, scalable need a number on the same line (warning)
-->

**Owner:** <name, role> · **BRD:** [BRD.md](BRD.md) · **Version:** 0.1 · **Date:** <yyyy-mm-dd>

## Overview

<What the product does, for whom, in 3 to 5 sentences.>

## Users and Roles

| Role | Can | Cannot |
|---|---|---|
| <role> | <actions> | <restrictions> |

## User Journeys

### J-1: <journey name>
1. <step>
2. <step>
Result: <what the user ends up with>

## Functional Requirements

### FR-1: <requirement>
Traces to: BO-1
Priority: Must
<What the system does, in one or two sentences.>

Acceptance criteria:
- Given <context>, when <action>, then <observable result>.
- Given <context>, when <edge case>, then <observable result>.

## Non-Functional Requirements

### NFR-1: <quality>
Target: <measurable target, e.g. "p95 under 800 ms over 5 minutes at 20 requests per second">
<How it is verified.>

## AI Agent

<!-- Delete this section if the product has no AI agent. -->
<What the agent is for and what it must refuse.>

- `tool_name` (read-only): <what it reads>
- `tool_name` (requires confirmation): <what it changes and what the user must confirm>

## Out of Scope

- <feature not in this release>

## Open Questions

- [ ] <question>
