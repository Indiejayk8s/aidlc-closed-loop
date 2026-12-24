<!-- GENERATED from context/product.md by scripts/context_sync.py. Do not edit here; edit context/product.md and re-run the script. -->

# Product context: Event Concierge

> Agreed product facts. Seeded from `docs/intent/vision.md`; BMad planning and AI-DLC
> Inception refine it. If this file and the vision disagree, this file is newer and wins.

## What and for whom
A web app for a community meetup group. **Members** browse events and RSVP; an **AI
concierge agent** answers questions about events and can RSVP or cancel for the member
after explicit confirmation. **Organizers** create events and see who is coming.

## MVP scope
- Event list and detail (seeded events plus organizer create/edit)
- RSVP and cancel, with a capacity limit (no waitlist)
- Concierge chat with tools `search_events` (read-only) and `manage_rsvp` (requires confirmation)
- Sign-in with Cognito, roles `member` and `organizer`

## Non-goals for the MVP
Waitlist, email notifications, payments, calendar sync, CSV export, mobile app.

## Success measures
- Find and RSVP to an event through the concierge in under 1 minute
- Every production change goes through the pipeline with all gates recorded
- A production finding becomes a GitHub issue within 5 minutes

## Open questions (resolve during Inception, then record in decisions.md)
- Does the concierge remember past conversations or start fresh each session?
- Lowest-cost model tier with acceptable answers (start with a Claude Haiku-class model)?
- Can anonymous visitors use the concierge, or only signed-in members?
