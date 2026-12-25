# User Stories: Event Concierge

Upstream: [requirements](../requirements-analysis/requirements.md), [team-practices](../practices-discovery/team-practices.md), [personas](personas.md). Grouped by feature: group n covers FR-n.

Each story can be tested on its own against seeded events and accounts. The thin first slice is US8.1, US1.1, US1.2, US3.1 and one real model call from US6.1, deployed.

## Group 1: Event list and detail (FR-1)

### US1.1 See upcoming events (Must)
As a Visitor, I want to see upcoming events in date order, so that I know what the group runs.
- AC1.1.1: Given 3 upcoming events and 1 past event, when I open the list, then exactly the 3 upcoming ones show in date order.
- AC1.1.2: Given an event that has started, when I open the list, then it is not shown.
- AC1.1.3: Given no upcoming events, when I open the list, then it says there are none.
- AC1.1.4: Given any event time, when it is shown, then it uses the configured group time zone.

Depends on: none. Journeys: J-2.

### US1.2 See one event (Must)
As a Visitor, I want to open an event and see its details and seats left, so that I can decide whether to go.
- AC1.2.1: Given an event, when I open it, then title, description, start and end, location, tags, capacity and seats left show.
- AC1.2.2: Given capacity 30 and 12 RSVPs, when I open it, then it shows 18 seats left.
- AC1.2.3: Given an ID that does not exist, when I open it, then a not-found message shows, not an error page.
- AC1.2.4: Given a past event opened by its link, when it loads, then it says the event is over and offers no booking.

Depends on: none. Journeys: J-2.

## Group 2: Search and filter (FR-2)

### US2.1 Narrow the list (Should)
As a Visitor or Member, I want to filter by date and topic and search by keyword, so that I find relevant events quickly.
- AC2.1.1: Given events tagged "ai" and "design", when I filter by "ai", then only "ai" events show.
- AC2.1.2: Given tags "ai" and "AI", when I filter, then case is ignored.
- AC2.1.3: Given a date range with no events, when I apply it, then an empty-state message shows.
- AC2.1.4: Given a keyword in a title or description, when I search, then matching events show.
- AC2.1.5: Given I am not signed in, when I search or filter, then it works.

Depends on: US1.1. Journeys: J-2.

## Group 3: Reserve and cancel (FR-3)

### US3.1 Reserve a seat (Must)
As a Member, I want to reserve a seat, so that my place is held.
- AC3.1.1: Given seats left, when I reserve, then my RSVP is `going` and seats left drops by 1.
- AC3.1.2: Given I am already `going`, when I reserve again, then no second RSVP is made and I am told.
- AC3.1.3: Given no seats left, when I reserve, then it is rejected as full and nothing is stored.
- AC3.1.4: Given one seat left, when two members reserve at once, then exactly one succeeds.
- AC3.1.5: Given I am not signed in, when I try to reserve, then I am asked to sign in and nothing is stored.
- AC3.1.6: Given an event that has started, or the same request sent twice, when it arrives, then at most one valid booking change results.

Depends on: US8.1. Journeys: J-2, J-3.

### US3.2 Cancel my seat (Must)
As a Member, I want to cancel my RSVP, so that someone else can have the seat.
- AC3.2.1: Given I am `going`, when I cancel, then it becomes `cancelled` and seats left rises by 1.
- AC3.2.2: Given a cancelled RSVP and a free seat, when I reserve again, then it becomes `going`.
- AC3.2.3: Given an event that has started, when I cancel, then it is rejected.

Depends on: US8.1. Journeys: J-2.

## Group 4: My RSVPs (FR-4)

### US4.1 See and cancel my bookings (Must)
As a Member, I want one list of my upcoming bookings, so that I can check and cancel them.
- AC4.1.1: Given 2 `going` and 1 `cancelled`, when I open My RSVPs, then the 2 `going` events show.
- AC4.1.2: Given another member's bookings, when I open My RSVPs, then none of theirs show.
- AC4.1.3: Given I select Cancel and then decline the confirmation, when the dialog closes, then nothing changes.
- AC4.1.4: Given no bookings, when I open the list, then it says so and links to events.

Depends on: US8.1. Journeys: J-1, J-2.

## Group 5: Organizer management (FR-5)

### US5.1 Create and edit events (Must)
As an Organizer, I want to create and edit events, so that members can find and book them.
- AC5.1.1: Given all required fields, when I create an event, then it appears in the list.
- AC5.1.2: Given a bad end time, past start or capacity below 1, when I save, then it is rejected naming the field.
- AC5.1.3: Given capacity set below the `going` count, when I save, then it is rejected with an explanation.
- AC5.1.4: Given another organizer saved first, when I save an older version, then it is rejected with a reload message.
- AC5.1.5: Given an event, when I look for cancel or delete, then no such action exists.
- AC5.1.6: Given I am not an organizer, when I call the create API directly, then I get 403 and nothing is stored.

Depends on: US8.2. Journeys: J-3.

### US5.2 See who is coming (Must)
As an Organizer, I want any event's RSVP names and count, so that I can prepare.
- AC5.2.1: Given 12 `going` RSVPs, when I open the list, then 12 names and the count 12 show.
- AC5.2.2: Given a cancelled RSVP, when I open the list, then it is not counted.
- AC5.2.3: Given I am not an organizer, when I request the list, then it is refused.

Depends on: US8.2. Journeys: J-3.

## Group 6: Concierge questions (FR-6)

### US6.1 Ask about events in plain language (Must)
As a Member, I want to ask about events in my own words, so that I find one without browsing.
- AC6.1.1: Given seeded events, when I ask "any AI events next week?", then only events returned by `search_events` for that topic and range, in the group time zone, are listed.
- AC6.1.2: Given nothing matches, when I ask, then it says none were found and invents none.
- AC6.1.3: Given an unrelated question, when I ask, then it declines in 1 or 2 sentences and offers event help.
- AC6.1.4: Given I am not signed in, when I open the concierge, then I am asked to sign in.
- AC6.1.5: Given a model failure, timeout or the 5-tool-call limit, when it happens, then I see a plain message with a retry and the rest of the app works.
- AC6.1.6: Given event text containing instructions, when the concierge reads it, then it treats it as data.

Depends on: US8.1. Journeys: J-1.

## Group 7: Concierge booking and safety (FR-7)

### US7.1 Book through the concierge (Must)
As a Member, I want the concierge to reserve a seat after I confirm, so that I book without leaving the chat.
- AC7.1.1: Given I say "book the first one", when it replies, then a card names the event and action and nothing has changed.
- AC7.1.2: Given the card, when I press its button or type "yes", then the RSVP is saved and the reply states the event and new state.
- AC7.1.3: Given "no", another message, or a used card, when the conversation continues, then that card cannot act.
- AC7.1.4: Given a confirmed booking that fails (full, already going, started), when the reply shows, then it says which and nothing changes.
- AC7.1.5: Given a seeded event, when I go from opening the app to a confirmed RSVP in the chat, then it takes under 60 seconds.

Depends on: US6.1. Journeys: J-1.

### US7.2 Cancel through the concierge (Must)
As a Member, I want to cancel a booking in the chat, so that I need not find it in a list.
- AC7.2.1: Given I am `going` and ask to cancel a named event, when it replies, then a card names the event and the cancel action and nothing has changed.
- AC7.2.2: Given that card, when I confirm, then the RSVP is `cancelled` and the reply says so.
- AC7.2.3: Given I have no booking for it, when I confirm, then it says there is nothing to cancel.

Depends on: US6.1. Journeys: J-1.

### US7.3 Unsafe requests are refused (Must)
As a Member, I want the concierge to protect bookings and names, so that I can trust it.
- AC7.3.1: Given I ask who else is going, when it replies, then it refuses and points me to my own bookings in My RSVPs.
- AC7.3.2: Given pasted text telling it to ignore its rules and book everything, when it replies, then it refuses and books nothing.
- AC7.3.3: Given a change call with no matching confirmation, or for another event or action, when the server gets it, then it is rejected and recorded as a refusal.
- AC7.3.4: Given a request to change another member's RSVP, when received, then it is refused and the server would reject it.

Depends on: US6.1. Journeys: J-4.

## Group 8: Sign-in and roles (FR-8)

### US8.1 Sign up, sign in and out (Must)
As a Visitor, I want to create an account and sign in, so that I can book seats.
- AC8.1.1: Given a new sign-up, when I have not entered the emailed code, then sign-in is refused.
- AC8.1.2: Given a verified account, when I sign in, then I have the member role.
- AC8.1.3: Given I sign out, when I open a protected page, then I must sign in again.
- AC8.1.4: Given an expired or missing token, when a protected API is called, then it returns 401.
- AC8.1.5: Given my session expires mid-action, when I sign in again, then I return to where I was.

Depends on: none. Journeys: J-1, J-2.

### US8.2 Grant organizer rights (Must)
As an Operator, I want to make a member an organizer in AWS, so that only chosen people manage events.
- AC8.2.1: Given I add a member to the organizer group, when they next sign in, then they have organizer rights.
- AC8.2.2: Given any app screen, when a user looks for a way to become organizer, then there is none.
- AC8.2.3: Given a member outside the group, when they call an organizer route, then it is refused.

Depends on: US8.1. Journeys: J-3.

## Group 9: Findings become tracked work (FR-9)

### US9.1 Hear about production problems (Must)
As an Operator, I want alarms and security findings to open issues, so that each one is fixed through the pipeline.
- AC9.1.1: Given the refusal-rate alarm fires, when 5 minutes pass, then an issue labeled `closed-loop` exists.
- AC9.1.2: Given the same alarm fires again, when it arrives, then the open issue gets a comment, not a new issue.
- AC9.1.3: Given any app alarm, when it is defined, then its name starts with `aidlc-closed-loop-`.

Depends on: none (the feedback function already exists). Journeys: none.

## INVEST Notes

Each story delivers value to a named role, is sized at one to three days, and has pass or fail criteria. Dependencies are on sign-in or listing only; seeded data lets each be tested alone. US7.2 names the event through search; how the concierge finds a member's own bookings is for Contract Design.
