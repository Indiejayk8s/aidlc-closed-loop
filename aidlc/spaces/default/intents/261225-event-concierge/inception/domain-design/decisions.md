# Architecture Decisions

Upstream: [requirements](../requirements-analysis/requirements.md), [stories](../user-stories/stories.md), [team-practices](../practices-discovery/team-practices.md).

## ADR-001: One Events component owns events and bookings

- **Context**: Reserving, cancelling and lowering capacity must never oversell (FR-3.1, FR-5).
- **Decision**: Events owns both Event and Rsvp, and the seat count.
- **Consequences**: Seat changes are one atomic write; the component is the largest one.
- **Alternatives Rejected**: Separate Events and Bookings, which would coordinate on every seat change.
- **Security**: Booking rules and ownership checks are enforced in one place.

## ADR-002: The server stores each proposed change and accepts a confirmation once

- **Context**: The agent must change a booking only after explicit confirmation (FR-7), and model output is untrusted.
- **Decision**: Concierge saves a Proposal (member, event, action); a button or "yes" acts once on the latest unused one.
- **Consequences**: Reused, retired or invented confirmations fail. One more record to keep and test.
- **Alternatives Rejected**: Judging the chat transcript, which can be forged by injected text and cannot be tested exactly.

## ADR-003: The concierge changes bookings only through Events

- **Context**: Screens and chat must apply the same rules.
- **Decision**: Concierge calls Events with the caller's identity; it has no booking logic or booking data of its own.
- **Consequences**: One set of rules and tests; the concierge depends on Events.
- **Alternatives Rejected**: The concierge writing bookings directly, which duplicates rules and widens what a bad prompt could reach.
- **Security**: The agent cannot act for another member.
