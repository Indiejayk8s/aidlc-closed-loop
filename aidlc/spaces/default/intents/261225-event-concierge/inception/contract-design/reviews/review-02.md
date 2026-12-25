## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-25T02:36:36Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Critical | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C2 `/concierge/confirm` and Rules | There is no way to tell the server the member declined. The card has "Not now" and "Keep it" buttons, but `/concierge/confirm` can only confirm, and only "any other message" retires a proposal. After a decline, the proposal stays usable for 5 minutes and a typed "yes" (for example to a later question from the concierge) would book or cancel what the member refused. This breaks FR-7.3 and AC7.1.3. | Add a decline operation (a decline route, or a `decision: confirm or decline` field) that retires the stored proposal, and say what it returns. | Resolved (reviewer) |
| R-02 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C2 Rules and C4 `Proposal` | Proposals are one per conversation (`pk` includes the conversation ID), so a member with two tabs or a new conversation has two usable cards. domain-design/components.md says confirmation acts on the latest unused proposal "of that member", and FR-7.3 says only the latest card is active. | Choose one. Either key the active proposal by member only, so a new card retires the older one, or change the domain design and requirement wording to "per conversation". | Resolved (reviewer) |
| R-03 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C2 Rules, typed "yes" | A typed "yes" changes a booking without the model deciding, but the contract never says which messages count ("Yes.", "yes please", "ok", "yes, but the other one"). Two builders would accept different things, and any misuse test has nothing exact to check. | State the matching rule (for example, the trimmed message equals "yes", ignoring case and final punctuation; everything else retires the card) and what the reply carries when "yes" arrives with no active card. | Resolved (reviewer) |
| R-04 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C1 `GET /events/{eventId}` | The route is public but adds `myRsvp` when a token is sent. An API Gateway HTTP API JWT authorizer (the chosen sign-in check) is either required on a route or absent; it has no optional mode. As written, the builder must either verify tokens inside the Lambda or trust an unchecked token. | Decide it here: keep the public route without `myRsvp` and add a signed-in route for the caller's state (in U1, since S2 shows "You're going"), or state that the Lambda verifies the token itself (signature, issuer, audience, expiry) and what an expired token returns. | Resolved (reviewer) |
| R-05 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C1 responses and `Error` | Rejections from the API Gateway authorizer (401) and throttling (429) come from the gateway as `{"message": ...}`, not the `{ error: { code, message } }` shape, and HTTP APIs cannot rewrite them. | Say that the web app handles 401 and 429 by status code, and that `UNAUTHENTICATED` and `RATE_LIMITED` bodies appear only when a function returns them. | Resolved (reviewer) |
| R-06 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C1 `timeZone` | Only the event list returns `timeZone`. A direct link to an event, My RSVPs, the event form and the confirmation card also must show times in the group zone (FR-1.3). C1 also does not say that `dateFrom` and `dateTo` are dates in that zone, as C3 does. | Give the web app one source for the zone (deploy-time setting, or a field on every response that carries times) and state the date filter rule in C1. | Resolved (reviewer) |
| R-07 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C1 spec block | `EventInput` has no field types, limits or required list, and request bodies are only descriptions. `PUT /events/{eventId}` lists no 400, 401, 403 or 404, although AC5.1.2 and AC5.1.6 need them on edit too; the RSVP list route lacks 401 and 404. | Write `EventInput` as a schema and add the missing responses. | Resolved (reviewer) |
| R-08 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C2 confirm and Failure behaviour | If a confirm times out after it succeeded, Retry returns 409 `PROPOSAL_NOT_ACTIVE`, so the member never sees the outcome. The same happens if the proposal is used up and the booking write then fails. | Say what the card shows on 409 after a retry (for example, reload the event and show the current booking state), or have a repeat confirm return the recorded outcome. | Resolved (reviewer) |
| R-09 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C3 | user-stories/stories.md leaves "how the concierge finds a member's own bookings" to this stage. C3 has no such call, `search_events` returns no RSVPs, and it is not listed as open. `reserve`, `cancel` and `manage_rsvp` also have no result for an event ID that does not exist. | State that cancellation is only by named event found through search (or add a caller-only lookup), and add a not-found result. | Resolved (reviewer) |
| R-10 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C4 and Ownership Rules | U1 ships `conversationId` with server-kept history, but units-generation/unit-of-work.md puts 7-day transcripts in U3. C4 also has no item for the per-member request limit that U1 must enforce. | Say U1 writes history with the 7-day expiry (or keeps none until U3), and add the rate counter item or list it as open. | Resolved (reviewer) |
| R-11 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C5 | Alarm names gain a stage suffix, but context/operations.md still lists names without it. The "U4 adds refusal" change to ops/feedback/handler.py is not in U4's unit description; without it the refusal alarm is filed as a bug, not a security issue. | Update context/operations.md in this gate's pull request and add the handler change (and its test) to U4. | Resolved (reviewer) |
| R-12 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C2 `/concierge/decline` | Decline answers 200 with no outcome "also when the card was already inactive", and a used card counts as inactive. If a confirm succeeded (its reply timed out, or it was pressed in another tab) and the member then presses "Not now" or "Keep it", the card would show "No change" although the booking did change. | When the card was already used, have decline return the recorded outcome (or 409), so the screen shows the real booking state. | New |
| R-13 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/contract-design/contract-summary.md > C2 Rules, repeat and typed "yes" | The retry rules cover only the button. A retried typed "yes" whose first try used the card is treated as an ordinary message, so the card never learns the outcome, and an unfinished booking is not completed. Also, a button repeat that completes an unrecorded try can report `already_going` or `not_going` for a change that this very confirmation made, which the card shows as a failure. | Say that after a failed typed "yes" the screen retries through `/concierge/confirm` with the card's details, or reloads the booking state. Say that on a repeat, `already_going` and `not_going` are shown as success for the matching action. | New |
| R-14 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1: First slice | C4 and the U3 line say chat history is written from U1, but U1's own description does not list keeping history or the 7-day expiry, so the U1 builder can miss it. | Add server-kept chat history with 7-day expiry to U1. | New |

> R-01 Reviewer note: `/concierge/decline` retires the stored card and returns `{ reply, conversationId }`. A related display gap is listed as a new finding.

> R-02 Reviewer note: One active card per member; C4 keys `Proposal` by member.

> R-03 Reviewer note: The typed "yes" matching rule and the no-active-card case are stated.

> R-04 Reviewer note: `myRsvp` is gone; a signed-in `GET /events/{eventId}/rsvp` in U1 replaces it.

> R-05 Reviewer note: The gateway's 401 and 429 bodies are handled by status code.

> R-06 Reviewer note: The time zone is a deploy-time setting for the API and web app; the date filters use it.

> R-07 Reviewer note: `EventInput` is a schema and the missing responses are listed.

> R-08 Reviewer note: A repeated button confirm returns the recorded outcome or 409. The typed path is listed as a new finding.

> R-09 Reviewer note: Cancel-by-name is stated and `not_found` added.

> R-10 Reviewer note: C4 has `Transcript` (written from U1) and `RateCount`.

> R-11 Reviewer note: `context/operations.md` records the stage suffix and U4 lists the handler change and its test.

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| none | Not run | The stage lists no validation tool; findings come from reading the contracts against the upstream artifacts, the existing tests and the feedback function. |

### Summary

All 11 earlier findings are resolved and the contracts are buildable. What remains is three small gaps, mainly in what the card shows after a timed-out confirmation.
