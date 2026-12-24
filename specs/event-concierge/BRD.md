# BRD: Event Concierge

**Owner:** Jayant Kumawat, operator · **Status:** Approved · **Version:** 1.0 · **Date:** 2026-12-24

> Sample input for the pipeline. It exists to exercise every stage of the AI-DLC closed
> loop end to end: requirements, build, UX, code and security testing, deployment to AWS
> with runtime security, and production findings flowing back as fixes.

## Problem Statement

Members of a community meetup group miss events because finding the right one means
scrolling long lists in a chat group. Organizers answer the same questions about time,
place and capacity by message, several times per event, and still lose track of who is
coming. The group wants one place where members can find an event and reserve a seat in
under a minute, and where organizers can see attendance without manual counting.

## Business Objectives

### BO-1: Members find and book events quickly
Members can find a relevant event and reserve a seat without scrolling or asking anyone.
Measure: median time from opening the app to a confirmed RSVP is under 60 seconds across the first 30 days.

### BO-2: Organizers stop answering repeat questions
Event questions are answered by the concierge from event data instead of by organizers.
Measure: at least 70% of concierge conversations end without the member contacting an organizer, over the first 30 days.

### BO-3: Organizers know attendance in advance
Organizers see an accurate count and list of who is coming for each event.
Measure: RSVP count shown to organizers matches the stored reservations for 100% of events.

### BO-4: Every change ships safely through the pipeline
The product only changes through the governed pipeline, and production problems come back as tracked work.
Measure: 100% of production deployments have recorded gate approvals, and a production finding becomes a tracked issue within 5 minutes.

## Stakeholders

| Role | Who | Interest | Decides |
|---|---|---|---|
| Sponsor and operator | Repository owner | A working, governed demo of the pipeline | Scope, budget, gate approvals, production releases |
| Organizer | Meetup organizers | Less messaging, accurate attendance | Event details and capacity |
| Member | Meetup members | Find and book events in under a minute | Their own RSVPs |

## Scope

### In scope
- Browse upcoming events and view event details
- Reserve and cancel a seat, limited by event capacity
- Ask an AI concierge about events in plain language and let it reserve or cancel a seat after the member confirms
- Organizers create and edit events and see who is coming
- Sign-in for members and organizers

### Out of scope
- Waitlists when an event is full
- Email or push notifications
- Payments or paid tickets
- Calendar sync and CSV export
- Native mobile apps

## Success Metrics

- Median time from opening the app to a confirmed RSVP is under 60 seconds.
- At least 70% of concierge conversations end without contacting an organizer.
- Fewer than 5% of normal event questions are refused by the concierge.
- 0 RSVPs are changed without the member's explicit confirmation.
- 100% of production releases have recorded approvals in AI-DLC and GitHub.

## Constraints

- Runs within AWS Free Tier credits; the monthly AWS budget alert is set at 20 USD.
- Demo scale: up to 50 members, 200 events and 10 concurrent users.
- Personal data is limited to email address and display name.
- Uses only the services and technology fixed in the shared context layer (`context/technical-environment.md`).

## Assumptions

- Members are comfortable signing in before using the concierge.
- A Claude Haiku-class model answers event questions acceptably at the lowest cost.
- Seeded sample events are enough to demonstrate every user journey.

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The concierge is manipulated into acting without confirmation (prompt injection) | Med | High | Server-side confirmation check, promptfoo misuse tests, refusal-spike alarm |
| Model cost exceeds the budget through abuse | Low | Med | Sign-in required, per-user throttling, token cap per request, budget alert |
| The concierge invents events that do not exist | Med | Med | Answers only from `search_events` results; tested before release |
| The pipeline demo stalls on a manual step | Med | Low | Runbook for every step; spec check blocks incomplete input early |

## Open Questions

- [x] Does the concierge remember past conversations?: No. Each chat session starts fresh; transcripts are kept 7 days for audit and quality checks only.
- [x] Can anonymous visitors use the concierge?: No. Browsing events is public; the concierge and RSVPs require sign-in.
- [x] Which model tier?: A Claude Haiku-class model, configurable without a code change.
