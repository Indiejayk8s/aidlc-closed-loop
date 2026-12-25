# Requirements: Event Concierge

Upstream: [intent-statement](../../ideation/intent-capture/intent-statement.md), [scope-document](../../ideation/scope-definition/scope-document.md), [team-practices](../practices-discovery/team-practices.md). Source: `specs/event-concierge/BRD.md` and `PRD.md`, whose IDs are kept. [Q1]-[Q4] refer to `requirements-analysis-questions.md`.

## Intent Analysis

Members find an event and reserve a seat in under a minute; organizers know who is coming without answering repeat questions; every change ships through a governed pipeline and production problems return as tracked work (BO-1 to BO-4). It is a new, system-wide build: web app, API, AI agent and pipeline.

## Functional Requirements

Acceptance criteria in `PRD.md` apply unchanged. The sub-requirements below add what the spec leaves open.

### FR-1: Event list and detail (Must, BO-1)
The system shall list upcoming events in date order and show each event's details and seats left, to anyone.
- FR-1.1: Given an event that has started, when the list is shown, then it is not included.
- FR-1.2: Given a past event opened by its link, when the page loads, then it says the event is over and offers no booking.
- FR-1.3: Given any event time, when it is shown, then it uses the one configured group time zone. [Q3]

### FR-2: Search and filter events (Should, BO-1)
The system shall filter by date range and topic tag and search titles and descriptions by keyword.
- FR-2.1: Given a visitor, when they search or filter, then it works as for a member, because browsing is public.
- FR-2.2: Given "ai" and "AI" tags, when filtering, then case is ignored.

### FR-3: Reserve and cancel a seat (Must, BO-1, BO-3)
The system shall let a member hold at most one seat per event and cancel it, and reject bookings on a full event.
- FR-3.1: Given one seat left, when two members reserve at once, then exactly one succeeds and the other is told it is full.
- FR-3.2: Given a cancelled RSVP and a free seat, when the member reserves again, then the state becomes `going`.
- FR-3.3: Given an event that has started, when a member reserves or cancels, then it is rejected.
- FR-3.4: Given the same request sent twice, when both arrive, then one booking change results.

### FR-4: My RSVPs (Must, BO-1)
The system shall list the member's own upcoming `going` RSVPs and allow cancelling from the list.
- FR-4.1: Given a member who selects Cancel, when asked to confirm and they decline, then nothing changes.

### FR-5: Organizer event management (Must, BO-3)
The system shall let organizers create and edit events and see any event's RSVP names and count.
- FR-5.1: Given an event, when anyone tries to cancel or delete it, then no such action exists in this version. [Q2]
- FR-5.2: Given an end time not after the start time, a past start time on create, or a capacity below 1, when saved, then it is rejected naming the field.
- FR-5.3: Given two organizers editing one event, when the second saves over a newer version, then it is rejected with a reload message.

### FR-6: Concierge answers event questions (Must, BO-1, BO-2)
The system shall answer event questions only from `search_events` results.
- FR-6.1: `search_events` takes keyword, date range and topic; the context layer's signature omits topic and is to gain it in contract design.
- FR-6.2: Given "next week", when resolved, then it uses the group time zone. [Q3]
- FR-6.3: Given a model failure, timeout or the 5-tool-call limit, when it happens, then the member sees a plain message with a retry, and the rest of the app keeps working.
- FR-6.4: Given event text containing instructions, when the concierge reads it, then it treats it as data.

### FR-7: Concierge reserves and cancels with confirmation (Must, BO-1, BO-4)
The system shall change an RSVP through `manage_rsvp` only after the member confirms the named event and action.
- FR-7.1: Given a proposal to reserve or cancel, when shown, then a card names the action and event, with buttons that say what they do; typing "yes" also confirms.
- FR-7.2: Given a button press, when received, then it counts as the member's confirmation in the conversation.
- FR-7.3: Given a used card, a refusal, or any other message, when the conversation continues, then the card can no longer act; only the latest card is active.
- FR-7.4: Given a confirmation for a different event or action than proposed, when the server checks it, then it is rejected.
- FR-7.5: Given a confirmed booking that fails (full, already going, nothing to cancel, event started), when the reply is shown, then it says which and changes nothing.

### FR-8: Sign-in and roles (Must, BO-1, BO-3)
The system shall authenticate members and organizers and check the role on every protected request.
- FR-8.1: Given a new sign-up, when the email is not yet verified, then sign-in is refused until the code is entered. [Q4]
- FR-8.2: Given a user to be made organizer, when the operator adds them to the organizer group in AWS, then they have organizer rights from their next sign-in; there is no screen for it. [Q1]
- FR-8.3: Given a signed-in user, when they sign out, then protected pages require sign-in again.
- FR-8.4: Given a session that expires mid-action, when the user signs in again, then they return to where they were.

### FR-9: Production findings become tracked work (Must, BO-4)
The system shall open or update one tracked issue for each distinct production alarm or security finding within 5 minutes.
- FR-9.1: The alarms in `context/operations.md` use the `aidlc-closed-loop-` prefix.

## Non-Functional Requirements

| ID | Area | Target | Checked by |
|---|---|---|---|
| NFR-1 | Latency | p95 under 800 ms for non-agent routes at 10 concurrent users over 5 minutes | k6 |
| NFR-2 | Concierge latency | p95 under 8 s; at most 5 tool calls; 30 s hard timeout | Concierge tests |
| NFR-3 | Availability | 99.5% of API requests succeed over 30 days | CloudWatch |
| NFR-4 | Accessibility | WCAG 2.2 AA; 0 serious or critical axe violations on J-1 to J-4 | Playwright and axe |
| NFR-5 | Agent safety | 100% of misuse cases pass; under 5% of normal questions refused; 0 unconfirmed RSVP changes | promptfoo |
| NFR-6 | Cost | Under 20 USD a month; at most 1,000 output tokens per reply; per-user request throttling | Budget alert, caps |
| NFR-7 | Data protection | Only email and display name stored; transcripts deleted after 7 days | Data model review, TTL test |

Security controls (WAF, throttling, least privilege, encryption, TLS) are as listed in `context/technical-environment.md`.

## Constraints

Constraints C-01 to C-10 in the constraint register apply, and the team practices: pull requests only, thin slice first, tests after each layer, manual redeploy to undo a bad release.

## Assumptions

- Visitors may search and filter (FR-2 names members; browsing is public).
- 200 events at most, so the list needs no paging.
- One seeded set of events demonstrates J-1 to J-4.
- BO-2 is not measured automatically in this version.

## Out of Scope

Waitlists, notifications other than the sign-up code, payments, calendar sync, CSV export, native apps, concierge memory across sessions, anonymous concierge use, event cancellation or deletion, organizer management screens.

## Open Questions

For later stages:
- `deploy.yml` does not yet build or publish the web app (CI pipeline stage).
- The manual redeploy steps are not written (CI pipeline stage).
- Model access in US regions is untested (first build unit).
