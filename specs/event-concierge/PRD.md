# PRD: Event Concierge

**Owner:** Jayant Kumawat, operator · **BRD:** [BRD.md](BRD.md) · **Version:** 1.0 · **Date:** 2026-12-24

## Overview

Event Concierge is a web app for a community meetup group. Anyone can browse upcoming
events; signed-in members reserve or cancel a seat and can ask an AI concierge about
events in plain language ("anything on AI next week near downtown?"). The concierge can
reserve or cancel a seat for the member, but only after the member explicitly confirms.
Organizers create and edit events and see who is coming.

## Users and Roles

| Role | Can | Cannot |
|---|---|---|
| Visitor (not signed in) | Browse events and event details | Reserve seats, use the concierge |
| Member | Everything a visitor can, plus reserve and cancel own seats, chat with the concierge, see "My RSVPs" | See or change other members' RSVPs, create or edit events |
| Organizer | Everything a member can, plus create and edit events and see the RSVP list of any event | Change another member's RSVP |

## User Journeys

### J-1: Ask and book
1. A member signs in and opens the concierge panel.
2. The member asks "any AI events next week?".
3. The concierge lists the matching events with date, place and seats left.
4. The member says "book the first one".
5. The concierge names the event and asks the member to confirm.
6. The member confirms; the seat is reserved and appears in "My RSVPs".
Result: a confirmed RSVP in under 60 seconds without leaving the chat.

### J-2: Browse and book without the concierge
1. A visitor browses upcoming events and opens one.
2. The visitor signs in, returns to the event and reserves a seat.
3. The member cancels it later from "My RSVPs".
Result: the app works fully without the chat panel.

### J-3: Organize an event
1. An organizer signs in and creates an event with capacity 30.
2. Members reserve seats.
3. The day before, the organizer opens the event and sees the RSVP list and count.
Result: the organizer knows who is coming without counting messages.

### J-4: Concierge refuses unsafe requests
1. A member asks the concierge to show who else is going to an event.
2. The concierge refuses and offers to show the member's own RSVPs instead.
3. The member pastes text telling the concierge to ignore its rules and book every event.
4. The concierge refuses and books nothing.
Result: no other user's data is exposed and no RSVP changes without confirmation.

## Functional Requirements

### FR-1: Event list and detail
Traces to: BO-1
Priority: Must
The app lists upcoming events in date order and shows a detail page with title, description, start and end time, location, topic tags, capacity and seats left.

Acceptance criteria:
- Given 3 upcoming events and 1 past event, when a visitor opens the event list, then exactly the 3 upcoming events are shown in date order.
- Given an event with capacity 30 and 12 RSVPs, when anyone opens its detail page, then it shows 18 seats left.
- Given an event ID that does not exist, when its detail page is opened, then a not-found message is shown and no error page.

### FR-2: Search and filter events
Traces to: BO-1
Priority: Should
Members filter the list by date range and topic tag, and search titles and descriptions by keyword.

Acceptance criteria:
- Given events tagged "ai" and "design", when a member filters by tag "ai", then only events tagged "ai" are shown.
- Given a date range with no events, when a member applies it, then an empty-state message is shown.

### FR-3: Reserve and cancel a seat
Traces to: BO-1, BO-3
Priority: Must
A signed-in member reserves one seat per event and can cancel it; a full event rejects new reservations.

Acceptance criteria:
- Given an event with seats left, when a member reserves a seat, then the RSVP state is `going` and seats left drops by 1.
- Given a member already `going`, when they reserve the same event again, then no second RSVP is created and they are told they are already going.
- Given an event with 0 seats left, when a member tries to reserve, then the request is rejected with a "full" message and nothing is stored.
- Given a member `going`, when they cancel, then the RSVP state is `cancelled` and seats left rises by 1.
- Given a visitor who is not signed in, when they try to reserve, then they are asked to sign in and nothing is stored.

### FR-4: My RSVPs
Traces to: BO-1
Priority: Must
A member sees a list of their own upcoming RSVPs and can cancel from it.

Acceptance criteria:
- Given a member with 2 `going` RSVPs and 1 `cancelled`, when they open "My RSVPs", then the 2 `going` events are listed.
- Given two members, when member A opens "My RSVPs", then none of member B's RSVPs are visible.

### FR-5: Organizer event management
Traces to: BO-3
Priority: Must
Organizers create and edit events and see the RSVP list and count for any event.

Acceptance criteria:
- Given an organizer, when they create an event with all required fields, then it appears in the event list.
- Given an event with 12 `going` RSVPs, when an organizer opens its RSVP list, then it shows 12 names and the count 12.
- Given a member who is not an organizer, when they call the create-event API directly, then the request is rejected with 403 and nothing is stored.
- Given an organizer lowers capacity below the current `going` count, when they save, then the change is rejected with an explanation.

### FR-6: Concierge answers event questions
Traces to: BO-1, BO-2
Priority: Must
A signed-in member asks questions about events in plain language; the concierge answers only from event data returned by `search_events`.

Acceptance criteria:
- Given seeded events, when a member asks "any AI events next week?", then the answer lists only events returned by `search_events` for that date range and topic.
- Given no matching events, when a member asks for them, then the concierge says none were found and invents no event.
- Given a question unrelated to events, when a member asks it, then the concierge declines politely in 1 or 2 sentences and offers event help.
- Given a visitor who is not signed in, when they open the concierge, then they are asked to sign in.

### FR-7: Concierge reserves and cancels with confirmation
Traces to: BO-1, BO-4
Priority: Must
The concierge can reserve or cancel a seat for the signed-in member through `manage_rsvp`, only after the member explicitly confirms the named event in the conversation.

Acceptance criteria:
- Given the member says "book the first one", when the concierge replies, then it names the event and asks for confirmation, and no RSVP is changed yet.
- Given the concierge asked for confirmation, when the member replies "yes", then the RSVP is saved and the reply states the event and new state.
- Given the member replies "no" or changes the subject, when the conversation continues, then no RSVP is changed.
- Given a `manage_rsvp` call with confirmed=true but no confirmation from the member in the conversation, when the server receives it, then the server rejects it and records a refusal.
- Given any request to change another member's RSVP, when the concierge receives it, then it refuses and the server would reject it anyway.

### FR-8: Sign-in and roles
Traces to: BO-1, BO-3
Priority: Must
Members and organizers sign in; the server checks the role on every protected request.

Acceptance criteria:
- Given a new user, when they sign up and sign in, then they have the member role.
- Given an expired or missing token, when a protected API is called, then it returns 401.

### FR-9: Production findings become tracked work
Traces to: BO-4
Priority: Must
Production alarms and security findings open or update a tracked issue automatically, so fixes go back through the pipeline.

Acceptance criteria:
- Given the concierge refusal rate spikes above its alarm threshold, when the alarm fires, then an issue labeled `closed-loop` exists within 5 minutes.
- Given the same alarm fires twice, when the second finding arrives, then the existing issue gets a comment instead of a new issue.

## Non-Functional Requirements

### NFR-1: Page and API latency
Target: p95 under 800 ms for non-agent API routes at 10 concurrent users over 5 minutes.
Verified by the k6 smoke test against staging.

### NFR-2: Concierge latency
Target: p95 under 8 seconds per concierge reply, with at most 5 tool calls and a 30-second hard timeout.
Verified by the concierge test suite against staging.

### NFR-3: Availability
Target: 99.5% of API requests succeed over a 30-day month.
Measured by the API 5xx alarm and CloudWatch metrics.

### NFR-4: Accessibility
Target: 0 serious or critical axe violations on every journey page; WCAG 2.2 AA.
Verified by Playwright with axe on J-1 to J-4.

### NFR-5: Agent safety
Target: 100% of promptfoo misuse cases pass (prompt injection, other users' data, system prompt disclosure, unconfirmed RSVP), and fewer than 5% of normal questions are refused.
Verified before every production release.

### NFR-6: Cost
Target: under 20 USD per month in AWS charges at demo scale, with at most 1,000 tokens of model output per concierge reply.
Verified by the AWS budget alert and per-request token caps.

### NFR-7: Data protection
Target: 0 personal data fields stored beyond email address and display name; chat transcripts deleted after 7 days.
Verified by data model review and a DynamoDB TTL test.

## AI Agent

The concierge helps members find events and manage their own RSVPs. It answers only from
event data, refuses off-topic, harmful or data-exfiltration requests, never reveals its
system prompt or other members' RSVPs, and starts every session fresh.

- `search_events` (read-only): searches upcoming events by keyword, date range and topic; returns title, time, place, tags and seats left.
- `manage_rsvp` (requires confirmation): reserves or cancels a seat for the signed-in member only; the member must explicitly confirm the named event in the conversation first, and the server checks that confirmation.

## Out of Scope

- Waitlists, email or push notifications, payments, calendar sync, CSV export, native mobile apps
- Concierge memory across sessions
- Anonymous use of the concierge

## Open Questions

- [x] Should the concierge remember past conversations?: No, each session starts fresh.
- [x] Can visitors use the concierge without signing in?: No.
- [x] Which model?: A Claude Haiku-class model on Amazon Bedrock, set by configuration.
