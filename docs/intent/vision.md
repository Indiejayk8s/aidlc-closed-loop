# Vision: Event Concierge

> Input document for the pipeline. BMad's planning agents turn it into a PRD, UX spec,
> architecture and stories; AI-DLC then builds from those. Change anything here before
> the first run; the agents treat it as data and ask about anything unclear.

## Executive Summary

Event Concierge is a small web app for a community group that runs meetups. Members
browse upcoming events and RSVP. An AI concierge agent answers questions about events in
plain language ("anything on AI next week near downtown?") and can RSVP or cancel on the
member's behalf, always asking for confirmation first. Organizers create events and see
who is coming.

The app exists to exercise an end-to-end AI-Driven Development Lifecycle: requirements,
build, UX/code/security testing, deployment to AWS with runtime security, and a closed
loop from production findings back into the backlog.

## Business Context

### Problem Statement
Members miss events because finding the right one means scrolling long lists, and
organizers spend time answering the same questions by message.

### Target Users and Stakeholders
- **Member**: browses events, asks the concierge, RSVPs.
- **Organizer**: creates and edits events, sees RSVP lists.
- **Operator** (the repo owner): runs the pipeline, approves gates, handles findings.

### Business Constraints
- Must run within the AWS Free Tier credits and free GitHub features for a public repo.
- Demo-scale: tens of users, hundreds of events.

### Success Metrics
- A member can find and RSVP to an event through the concierge in under 1 minute.
- Every change reaches production only through the pipeline, with all gates recorded.
- A production finding (alarm or security finding) becomes a GitHub issue within 5 minutes.

## Full Scope Vision

### Feature Areas
1. **Events**: list, search by date/topic/location, event detail page.
2. **RSVP**: RSVP, cancel, capacity limit with waitlist.
3. **AI concierge**: chat panel; answers questions from event data only; can RSVP/cancel
   through tools after explicit confirmation; refuses unrelated or unsafe requests.
4. **Organizer console**: create/edit events, view RSVP list, export CSV.
5. **Accounts**: sign-up/sign-in for members and organizers.

### User Journeys
- **Ask and book**: member opens chat, asks for AI events next week, agent lists 2 options,
  member says "book the first", agent asks to confirm, member confirms, RSVP is saved and
  shown in "My RSVPs".
- **Organize**: organizer signs in, creates an event with capacity 30, shares the link,
  checks the RSVP list the day before.

## MVP Scope

### Objective
Ship the smallest version that shows UI, backend, data and an AI agent working together in
production behind the full pipeline.

### Features In Scope
- Event list and detail pages (seeded sample events plus organizer create/edit).
- RSVP and cancel, with capacity limit (no waitlist yet).
- AI concierge chat with two tools: `search_events` and `manage_rsvp` (RSVP/cancel with
  confirmation).
- Sign-in with Amazon Cognito (member and organizer roles).

### Not in the first release
- Waitlist, email notifications, payments, calendar sync, CSV export, mobile app.

### Open Questions
- Should the concierge remember past conversations, or start fresh each session?
- Which model tier gives acceptable answers at the lowest cost (Claude Haiku-class first)?
- Should anonymous visitors be able to chat with the concierge, or only signed-in members?
