# Components: Event Concierge

Upstream: [requirements](../requirements-analysis/requirements.md), [stories](../user-stories/stories.md), [team-practices](../practices-discovery/team-practices.md). Choices Q1 and Q2 are in `domain-design-questions.md`.

```yaml
components:
  - name: WebApp
    summary: The screens and the concierge panel.
    behaviour: >
      Shows screens S1-S8. Holds no business rules that the server does not also enforce.
      Sends only the signed-in user's token; shows the confirmation card for a stored proposal.
    responsibilities:
      - Event, booking, organizer and sign-in screens
      - Concierge panel and confirmation card
    depends_on:
      - component: Events
        interaction: browse, book, cancel, organize
        style: sync
      - component: Concierge
        interaction: chat and confirm
        style: sync
    dependents: []
    external_dependencies:
      - name: Cognito user pool
        kind: third-party-api
        purpose: sign-up, email verification, sign-in
    entities: []
  - name: Events
    summary: Owns events, seats and bookings.
    behaviour: >
      Lists and shows events; creates and edits them for organizers. Reserves and cancels for the
      caller only. Seat count and booking change together, so capacity is never exceeded. Rejects
      changes on started events, capacity below bookings, and stale edits. One booking per member
      per event; a repeated request changes nothing.
    responsibilities:
      - Event and RSVP data and all their rules
      - Search by keyword, date range and topic
      - RSVP list for organizers and My RSVPs for members
    depends_on:
      - component: AccessControl
        interaction: identify the caller and check the role
        style: sync
    dependents:
      - component: WebApp
        interaction: browse, book, cancel, organize
      - component: Concierge
        interaction: search, and book or cancel after confirmation
    external_dependencies:
      - name: DynamoDB table
        kind: database
        purpose: events and bookings
    entities:
      - name: Event
        identifier: eventId
        attributes: [eventId, title, description, startsAt, endsAt, location, tags, capacity, goingCount, version]
      - name: Rsvp
        identifier: rsvpId
        attributes: [rsvpId, eventId, memberId, displayName, state]
  - name: Concierge
    summary: Answers event questions and proposes booking changes.
    behaviour: >
      Runs a bounded model loop of at most 5 tool turns with a 30 second timeout. Answers only from
      search results. Treats user and event text as untrusted. A change request stores one Proposal
      naming member, event and action, and changes nothing. A button press or typed "yes" acts on
      the latest unused proposal of that member once; any other message retires it. The model never
      sets confirmation by itself. Calls Events with the caller's identity. Records refusals.
    responsibilities:
      - Conversation with the model and its two tools
      - Proposals and confirmation
      - Transcripts kept 7 days
    depends_on:
      - component: Events
        interaction: search, and book or cancel after confirmation
        style: sync
      - component: AccessControl
        interaction: require a signed-in member
        style: sync
    dependents:
      - component: WebApp
        interaction: chat and confirm
    external_dependencies:
      - name: Amazon Bedrock
        kind: third-party-api
        purpose: the language model
      - name: DynamoDB table
        kind: database
        purpose: proposals and transcripts
    entities:
      - name: Proposal
        identifier: proposalId
        attributes: [proposalId, memberId, eventId, action, state, createdAt]
        references:
          - entity: Event
            owned_by: Events
            relationship: each proposal names one event
      - name: TranscriptEntry
        identifier: entryId
        attributes: [entryId, memberId, role, text, createdAt, expiresAt]
  - name: AccessControl
    summary: Turns a sign-in token into a caller and role.
    behaviour: >
      Missing or expired token gives 401; a non-organizer on an organizer action gets 403.
      New members get the member role; organizer membership is granted by the operator in AWS.
      Provides the display name from the token.
    responsibilities:
      - Caller identity and role checks
    depends_on: []
    dependents:
      - component: Events
        interaction: identify the caller and check the role
      - component: Concierge
        interaction: require a signed-in member
    external_dependencies:
      - name: Cognito user pool
        kind: third-party-api
        purpose: tokens, groups and display name
    entities: []
  - name: FindingsRouter
    summary: Turns alarms and security findings into tracked issues.
    behaviour: >
      Already provided in infra/closed-loop and not rebuilt. One issue per fingerprint; repeats add
      a comment. The app adds alarms named aidlc-closed-loop-*.
    responsibilities:
      - Opening and updating issues
    depends_on: []
    dependents: []
    external_dependencies:
      - name: EventBridge and GitHub
        kind: third-party-api
        purpose: receive findings and open issues
    entities: []
```

## Component Diagram

```mermaid
graph TD
  WebApp -->|browse, book, organize| Events
  WebApp -->|chat, confirm| Concierge
  Concierge -->|search, book after confirmation| Events
  Concierge -->|signed-in member| AccessControl
  Events -->|caller and role| AccessControl
  FindingsRouter
```

Text form: WebApp calls Events and Concierge; Concierge calls Events and AccessControl; Events calls AccessControl; FindingsRouter stands alone.

## Component Summary

| Component | Purpose | Depends On | Dependents | Entities Owned |
|---|---|---|---|---|
| WebApp | Screens and chat panel | Events, Concierge | none | none |
| Events | Events and bookings | AccessControl | WebApp, Concierge | Event, Rsvp |
| Concierge | Questions and proposals | Events, AccessControl | WebApp | Proposal, TranscriptEntry |
| AccessControl | Caller and role | none | Events, Concierge | none |
| FindingsRouter | Findings to issues | none | none | none |

## Entity Ownership

| Entity | Owning Component | Identifier | Attributes | References |
|---|---|---|---|---|
| Event | Events | eventId | title, description, startsAt, endsAt, location, tags, capacity, goingCount, version | none |
| Rsvp | Events | rsvpId | eventId, memberId, displayName, state | Event |
| Proposal | Concierge | proposalId | memberId, eventId, action, state, createdAt | Event |
| TranscriptEntry | Concierge | entryId | memberId, role, text, createdAt, expiresAt | none |

## External Dependencies

| Component | Dependency | Kind | Purpose |
|---|---|---|---|
| WebApp, AccessControl | Cognito | third-party-api | accounts and tokens |
| Events, Concierge | DynamoDB | database | data |
| Concierge | Bedrock | third-party-api | model |
| FindingsRouter | EventBridge, GitHub | third-party-api | findings and issues |

## Rationale

| Component | Why separate |
|---|---|
| WebApp | Runs in the browser and changes with the screens |
| Events | Owns the data whose seat count must stay correct |
| Concierge | Handles untrusted model output; different risk and change rate |
| AccessControl | One place for identity and role checks |
| FindingsRouter | Already built, separate lifecycle |

Alternatives Rejected: separate Events and Bookings components (every seat change would need the two to coordinate).
