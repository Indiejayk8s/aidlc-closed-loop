# Personas: Event Concierge

Upstream: [requirements](../requirements-analysis/requirements.md), [team-practices](../practices-discovery/team-practices.md). Roles come from `specs/event-concierge/PRD.md`.

## Member (primary)

- **Who**: a signed-in person in the meetup group.
- **Goals**: find a relevant event and hold a seat in under a minute; cancel without asking anyone.
- **Pain points**: event details scattered across chat messages; unsure whether seats are left.
- **Context**: often on a phone, between other things.

## Organizer (primary)

- **Who**: a member given organizer rights by the operator.
- **Goals**: publish events and know who is coming.
- **Pain points**: counting replies by hand; answering the same questions repeatedly.
- **Context**: prepares events days ahead, checks numbers the day before.

## Visitor (secondary)

- **Who**: anyone not signed in.
- **Goals**: see what the group runs before joining.
- **Pain points**: having to sign up just to look.
- **Context**: arrives from a shared link.

## Operator (supporting)

- **Who**: the person who runs the service.
- **Goals**: grant organizer rights; learn about production problems without watching dashboards.
- **Pain points**: problems noticed late and fixed without a record.
- **Context**: part-time, works in AWS and GitHub.

## Relationships and Priority

Member, then Organizer, Visitor, Operator. A visitor becomes a member by signing up; the operator turns a member into an organizer.
