# Bolt Plan: Event Concierge

A Bolt is one build pass over a piece of the work, ending in something that runs. Each Bolt is one unit, squash-merged into `main` through a pull request.

Upstream: [requirements](../requirements-analysis/requirements.md), [stories](../user-stories/stories.md), [mockups](../refined-mockups/mockups.md), [components](../domain-design/components.md), [unit-of-work](../units-generation/unit-of-work.md), [unit-of-work-dependency](../units-generation/unit-of-work-dependency.md), [unit-of-work-story-map](../units-generation/unit-of-work-story-map.md), [contract-summary](../contract-design/contract-summary.md), [team-practices](../practices-discovery/team-practices.md).

## Sequence

### Bolt 1: u1-first-slice (walking skeleton)

The walking skeleton is the thinnest version that runs end to end.

- **Starts with**: creating the us-east-1 firewall and calling the AI model in us-east-2. If the account refuses either, stop and ask.
- **Done when**: deployed to staging; a new member signs up, browses, reserves a seat and asks the concierge a question answered by the real model; the existing e2e, performance and AI security tests pass; `app/api` line coverage is at least 80%; you approve it.
- **Proves**: the account allows what the design needs, and the pieces connect through the pipeline.
- **Demo**: sign in, reserve, ask "what is on next week?".
- **Contracts**: C1, C2, C3, C4, and C5 for API, Lambda and latency alarms.

### Bolt 2: u2-events-bookings

- **Done when**: cancel, search and filters, My RSVPs and the organizer screens work in staging; J-2 and J-3 tests with accessibility checks pass.
- **Proves**: seat counts and roles hold up under real use.
- **Demo**: an organizer creates an event; a member books it, then cancels.

### Bolt 3: u3-concierge

- **Done when**: the concierge books and cancels only after confirmation; decline, expiry and exact "yes" behave as contracted; misuse tests pass; J-1 (within 60 seconds) and J-4 pass.
- **Proves**: the model cannot change a booking on its own.
- **Demo**: ask it to book, decline, ask again, confirm.

### Bolt 4: u4-findings-loop

- **Done when**: each app alarm, fired by hand in staging, opens one issue with the right route.
- **Proves**: production problems come back as tracked work.
- **Demo**: fire the refusal alarm and show the security issue.
