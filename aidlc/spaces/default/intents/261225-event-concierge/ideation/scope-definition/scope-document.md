# Scope Document: Event Concierge

Upstream: [intent-statement](../intent-capture/intent-statement.md), [feasibility-assessment](../feasibility/feasibility-assessment.md), [constraint-register](../feasibility/constraint-register.md).

## In Scope

| Requirement | Capability | Priority | Objective |
|---|---|---|---|
| FR-1 | Event list and detail | Must | BO-1 |
| FR-2 | Search and filter events | Should | BO-1 |
| FR-3 | Reserve and cancel a seat | Must | BO-1, BO-3 |
| FR-4 | My RSVPs | Must | BO-1 |
| FR-5 | Organizer event management | Must | BO-3 |
| FR-6 | Concierge answers event questions | Must | BO-1, BO-2 |
| FR-7 | Concierge reserves and cancels with confirmation | Must | BO-1, BO-4 |
| FR-8 | Sign-in and roles | Must | BO-1, BO-3 |
| FR-9 | Production findings become tracked work | Must | BO-4 |

NFR-1 to NFR-7 in `specs/event-concierge/PRD.md` apply, and journeys J-1 to J-4 are each tested end to end with an accessibility check.

## Out of Scope

Waitlists, email or push notifications, payments, calendar sync, CSV export, native mobile apps, concierge memory across sessions, anonymous use of the concierge.

## Limits and Trade-offs

- If something has to be reduced, cut FR-2 first. The confirmation check, the security controls and the tests are never cut.
- Constraints C-01 to C-10 in the constraint register apply. There is no deadline.
- Deployment to AWS runs through the existing GitHub Actions workflow, although the `mvp` plan skips the Operation stages.

## Value Stream

A member finds an event (FR-1, FR-2, FR-6), reserves a seat (FR-3, FR-7) and reviews it (FR-4). An organizer publishes events and sees attendance (FR-5). Production findings return as tracked work (FR-9). Sign-in (FR-8) underlies all of these.
