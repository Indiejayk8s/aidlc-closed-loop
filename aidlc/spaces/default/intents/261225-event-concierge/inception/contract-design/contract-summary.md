# Contract Summary: Event Concierge

Upstream: [unit-of-work](../units-generation/unit-of-work.md), [unit-of-work-dependency](../units-generation/unit-of-work-dependency.md), [components](../domain-design/components.md), [requirements](../requirements-analysis/requirements.md). Choices Q1 to Q3 are in `contract-design-questions.md`.

## Contracts

| # | Provider Unit | Consumer | Mechanism | Owner |
|---|---|---|---|---|
| C1 | U1 (extended by U2) | External: web app | REST, JSON | U1 |
| C2 | U1 (extended by U3) | External: web app, security tests | REST, JSON | U1 |
| C3 | U1 (extended by U2) | U1 and U3 concierge | In-process TypeScript interface | U1 |
| C4 | U1, U3 | U2, U3 | Shared DynamoDB table | U1 |
| C5 | U1, U3 | U4 and the closed loop | CloudWatch metrics and alarm events | U4 |

## C1: Events API

All paths are under `/api/v1`, same origin as the web app (CloudFront routes `/api/*`). Signed-in calls send `Authorization: Bearer <Cognito ID token>`. Each route is either public or behind the JWT authorizer, never both; public routes ignore any token.

Time zone: one group time zone, a stack setting given to both the API and the web app at deploy time. The web app shows every time in it; `dateFrom` and `dateTo` are dates in it.

```yaml
openapi: 3.1.0
info: { title: Event Concierge API, version: "1" }
security: [ { cognito: [] } ]
paths:
  /events:
    get:
      summary: Upcoming events in date order. Filters are added by U2.
      security: []
      parameters:
        - { name: q, in: query, schema: { type: string, maxLength: 100 } }
        - { name: dateFrom, in: query, schema: { type: string, format: date } }
        - { name: dateTo, in: query, schema: { type: string, format: date } }
        - { name: topic, in: query, schema: { type: string }, description: case ignored }
      responses: { "200": { description: "{ events: Event[] }" }, "400": { description: VALIDATION } }
    post:
      summary: Create an event (organizer, U2)
      requestBody: { content: { application/json: { schema: { $ref: "#/components/schemas/EventInput" } } } }
      responses: { "201": { description: Event }, "400": { description: VALIDATION }, "401": {}, "403": { description: FORBIDDEN } }
  /events/{eventId}:
    get:
      summary: One event
      security: []
      responses: { "200": { description: Event }, "404": { description: NOT_FOUND } }
    put:
      summary: Edit an event (organizer, U2)
      requestBody: { content: { application/json: { schema: { allOf: [ { $ref: "#/components/schemas/EventInput" }, { type: object, required: [version], properties: { version: { type: integer } } } ] } } } }
      responses: { "200": { description: Event }, "400": { description: VALIDATION }, "401": {}, "403": { description: FORBIDDEN }, "404": { description: NOT_FOUND }, "409": { description: "STALE_VERSION, CAPACITY_BELOW_BOOKINGS or EVENT_STARTED" } }
  /events/{eventId}/rsvp:
    get:
      summary: The caller's own state for this event (U1)
      responses: { "200": { description: "{ state: going | cancelled | none }" }, "401": {}, "404": { description: NOT_FOUND } }
    put:
      summary: Reserve for the caller. Repeating it changes nothing.
      responses: { "200": { description: "{ state: going, event: Event }" }, "401": {}, "404": { description: NOT_FOUND }, "409": { description: EVENT_FULL or EVENT_STARTED } }
    delete:
      summary: Cancel the caller's seat (U2). Repeating it changes nothing.
      responses: { "200": { description: "{ state: cancelled or none, event: Event }" }, "401": {}, "404": { description: NOT_FOUND }, "409": { description: EVENT_STARTED } }
  /events/{eventId}/rsvps:
    get:
      summary: Names and count (organizer, U2)
      responses: { "200": { description: "{ count: integer, names: string[] }" }, "401": {}, "403": { description: FORBIDDEN }, "404": { description: NOT_FOUND } }
  /me/rsvps:
    get:
      summary: The caller's upcoming going RSVPs (U2)
      responses: { "200": { description: "{ events: Event[] }" }, "401": {} }
components:
  securitySchemes:
    cognito: { type: http, scheme: bearer, bearerFormat: JWT }
  schemas:
    Event:
      type: object
      properties:
        eventId: { type: string }
        title: { type: string }
        description: { type: string }
        startsAt: { type: string, format: date-time }
        endsAt: { type: string, format: date-time }
        location: { type: string }
        tags: { type: array, items: { type: string } }
        capacity: { type: integer, minimum: 1 }
        seatsLeft: { type: integer, minimum: 0 }
        version: { type: integer }
    EventInput:
      type: object
      required: [title, description, startsAt, endsAt, location, capacity]
      properties:
        title: { type: string, minLength: 1, maxLength: 120 }
        description: { type: string, minLength: 1, maxLength: 2000 }
        startsAt: { type: string, format: date-time }
        endsAt: { type: string, format: date-time, description: after startsAt }
        location: { type: string, minLength: 1, maxLength: 200 }
        tags: { type: array, maxItems: 10, items: { type: string, minLength: 1, maxLength: 30 } }
        capacity: { type: integer, minimum: 1 }
    Error:
      type: object
      properties:
        error:
          type: object
          properties:
            code:
              type: string
              enum: [VALIDATION, UNAUTHENTICATED, FORBIDDEN, NOT_FOUND, EVENT_FULL, EVENT_STARTED, STALE_VERSION, CAPACITY_BELOW_BOOKINGS, PROPOSAL_NOT_ACTIVE, RATE_LIMITED, CONCIERGE_UNAVAILABLE, INTERNAL]
            message: { type: string }
            field: { type: string, description: set for VALIDATION }
```

The sign-in check and the gateway throttle answer 401 and 429 before any function runs, with the gateway's own body. The web app decides on the status code for those two; `UNAUTHENTICATED` and `RATE_LIMITED` bodies appear only when a function returns them.

## C2: Concierge API

```yaml
openapi: 3.1.0
info: { title: Concierge API, version: "1" }
paths:
  /concierge:
    post:
      summary: One chat message from a signed-in member
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [message]
              properties:
                message: { type: string, description: length limit set by configuration }
                conversationId: { type: string, description: omit to start a new conversation }
      responses:
        "200":
          content:
            application/json:
              schema:
                type: object
                required: [reply, conversationId]
                properties:
                  reply: { type: string }
                  conversationId: { type: string }
                  proposal:
                    type: object
                    description: present when a card should be shown (U3)
                    properties:
                      proposalId: { type: string }
                      action: { type: string, enum: [reserve, cancel] }
                      eventId: { type: string }
                      eventTitle: { type: string }
                      startsAt: { type: string, format: date-time }
                      expiresAt: { type: string, format: date-time }
                  outcome: { $ref: "#/components/schemas/Outcome" }
        "400": { description: VALIDATION }
        "401": {}
        "429": { description: RATE_LIMITED }
        "503": { description: CONCIERGE_UNAVAILABLE }
  /concierge/confirm:
    post:
      summary: The confirm button on a card (U3)
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [conversationId, proposalId, action, eventId]
              properties:
                conversationId: { type: string }
                proposalId: { type: string }
                action: { type: string, enum: [reserve, cancel] }
                eventId: { type: string }
      responses:
        "200": { description: "{ reply, conversationId, outcome }" }
        "400": { description: VALIDATION }
        "401": {}
        "409": { description: PROPOSAL_NOT_ACTIVE }
        "429": { description: RATE_LIMITED }
        "503": { description: CONCIERGE_UNAVAILABLE }
  /concierge/decline:
    post:
      summary: The "Not now" or "Keep it" button (U3). Retires the card; never changes a booking.
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [conversationId, proposalId]
              properties:
                conversationId: { type: string }
                proposalId: { type: string }
      responses:
        "200": { description: "{ reply, conversationId }, also when the card was already inactive" }
        "400": { description: VALIDATION }
        "401": {}
components:
  schemas:
    Outcome: { type: string, enum: [booked, cancelled, already_going, not_going, full, event_started, not_found] }
```

Rules:
- A member has at most one active proposal, across all conversations and tabs. A new one replaces it.
- It works once and expires 5 minutes after it is made. A decline, or any other message from that member, retires it.
- Typed confirmation: the message, trimmed, lower-cased and without a final `.` or `!`, is exactly `yes`, sent with the proposal's `conversationId`. Anything else, including "yes please" or "ok", confirms nothing. A `yes` with no active proposal is an ordinary message and changes no booking.
- A confirm whose action or event differs from the stored proposal returns 409 and changes nothing.
- Repeating a confirm of the same proposal returns the recorded outcome without acting again. If the first try stopped before recording one, the repeat completes it (reserve and cancel are safe to repeat). If the card was replaced or declined, the answer is 409 and the screen reloads the event's current booking state.
- The server keeps the history. A `conversationId` that is unknown or belongs to someone else starts a new conversation and reveals nothing.
- The model loop stops early enough for the reply to return inside the 30 second limit, with a plain message and no booking change.

## C3: Events interface used by the concierge

```yaml
# shared-schema: TypeScript interface; the caller identity always comes from the token, never from the model
Caller: { memberId: string, displayName: string, role: member | organizer }
search_events:   # read-only
  input: { query?: string, dateFrom?: date, dateTo?: date, topic?: string }
  output: Event[]   # no member names or RSVPs
reserve: { input: { caller: Caller, eventId: string }, output: Outcome }   # booked | already_going | full | event_started | not_found
cancel:  { input: { caller: Caller, eventId: string }, output: Outcome }   # cancelled | not_going | event_started | not_found
manage_rsvp:     # requires confirmation; the model's call only creates a proposal
  input: { action: reserve | cancel, eventId: string }
  output: { proposalId: string, expiresAt: date-time } | { outcome: not_found }
```

The concierge has no tool that lists a member's bookings. A member cancels by naming the event; it is found with `search_events`, and `cancel` answers `not_going` if there was no seat. The full list is on My RSVPs.

## C4: Shared table

```yaml
# shared-schema: DynamoDB single table (pk, sk; GSI1 for events by date)
Event:       { pk: "EVENT#<eventId>", sk: "META", gsi1pk: "EVENTS", gsi1sk: "<startsAt UTC>#<eventId>" }
Rsvp:        { pk: "EVENT#<eventId>", sk: "RSVP#<memberId>" }   # one per member per event
Proposal:    { pk: "MEMBER#<memberId>", sk: "PROPOSAL", ttl: epoch }   # one per member; holds conversationId, state, outcome
Transcript:  { pk: "CONV#<memberId>#<conversationId>", sk: "MSG#<time>", ttl: "createdAt + 7 days" }   # written from U1
RateCount:   { pk: "MEMBER#<memberId>", sk: "RATE#<window>", ttl: "end of window" }   # U1 request limit
rules:
  - Only Events writes Event and Rsvp items; only Concierge writes Proposal, Transcript and RateCount items.
  - Booking changes the Rsvp item and Event goingCount in one transaction conditional on capacity.
  - Claiming and replacing a Proposal are conditional writes.
```

## C5: Alarms to the closed loop

```yaml
# shared-schema
alarmName: "aidlc-closed-loop-<signal>-<stage>"   # both stages share one account and region, so names need the stage
signals:
  api-5xx: { unit: U1 }
  lambda-errors: { unit: U1 }
  latency-p95: { unit: U1 }
  bedrock-throttles: { unit: U3 }
  agent-refusal-spike: { unit: U3, metric: "aidlc-closed-loop/ConciergeRefusals, dimension Stage, emitted by the concierge" }
  waf-blocked-spike: { unit: U4, note: "defined in us-east-1, event forwarded to us-east-2" }
event: "CloudWatch Alarm State Change, state ALARM, read by the existing feedback function"
routing: "the existing function marks names containing waf, security, auth or injection as security; U4 adds refusal, with a test"
```

## Failure behaviour

| Boundary | Failure | Behaviour |
|---|---|---|
| Web app to C1, C2 | error or timeout | plain message with Retry; nothing retries automatically |
| Reserve, cancel | sent twice | one change |
| Confirm | retried | recorded outcome, or 409 and the current state is shown |
| Concierge to model | error, timeout, 5 tool turns | 503 or plain reply; rest of the app keeps working |
| Alarm to issue | function fails | existing retries and dead-letter queue |

## Ownership Rules

- The owner unit keeps the spec; `app/api/openapi.yaml` holds C1 and C2 and changes in the same pull request as the code.
- Additive changes are allowed in `/api/v1`; consumers ignore unknown fields.
- A breaking change needs a gate approval and, once released, a new version path.
- U1 ships `/concierge` with `message`, `reply` and `conversationId`; U3 adds `proposal`, `outcome`, `/concierge/confirm` and `/concierge/decline` without changing them.

## Open Questions

| Contract | Question | Blocks |
|---|---|---|
| C2 | Numbers for message length and per-member request limit (NFR Requirements) | U1 |
| C4 | Index for My RSVPs (Functional Design) | U2 |
| C5 | How the us-east-1 alarm event is forwarded, and who runs that step (Infrastructure Design) | U4 |
