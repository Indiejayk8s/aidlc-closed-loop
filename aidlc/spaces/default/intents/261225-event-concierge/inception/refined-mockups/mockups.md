# Mockups: Event Concierge

Upstream: [wireframes](../../ideation/rough-mockups/wireframes.md), [user-flow](../../ideation/rough-mockups/user-flow.md), [stories](../user-stories/stories.md), [requirements](../requirements-analysis/requirements.md), [team-practices](../practices-discovery/team-practices.md). Screen numbers S1-S7 are kept; S8 is new.

Plain light style, plain CSS, two layouts: phone (under 768px) and wider. Journeys J-1 to J-4 follow `user-flow.md`.

## Screen Map

| Screen | Route | Stories |
|---|---|---|
| S1 Events | `/` | US1.1, US2.1 |
| S2 Event detail | `/events/:id` | US1.2, US3.1, US3.2 |
| S3 Sign in / sign up | `/sign-in` | US8.1 |
| S8 Verify email | `/verify` | US8.1 |
| S4 My RSVPs | `/my-rsvps` | US4.1 |
| S5 Concierge panel | overlay on any screen | US6.1, US7.1-US7.3 |
| S6 Event form | `/events/new`, `/events/:id/edit` | US5.1 |
| S7 RSVP list | `/events/:id/rsvps` | US5.2 |

US8.2 (organizer rights) and US9.1 (alarms) have no screen.

## Header

```
Visitor:  Event Concierge   Events                      [Ask] [Sign in]
Member:   Event Concierge   Events  My RSVPs   [Ask]  Priya  [Sign out]
Phone:    Event Concierge                               [Ask] [Menu]
```

"Skip to content" comes first. On phones, Menu holds Events, My RSVPs, the name and Sign out or Sign in.

## S1 Events

```
| Upcoming events                               [New event]*  |
| Search [________]  From [____]  To [____]  Tag [All v]      |
| +---------------------------------------------------------+ |
| | AI Meetup        Thu 7 Jan 18:00        12 seats left   | |
| | Downtown Library  #ai                                   | |
| +---------------------------------------------------------+ |
| | Design Night     Sat 9 Jan 17:00        Full            | |
| +---------------------------------------------------------+ |
  * organizers only. Times show in the group time zone.
```

Phone: filters stack behind a "Filters" button; cards are full width.

## S2 Event detail

```
Open:     18 seats left                 [ Reserve a seat ]
Booked:   You're going                  [ Cancel my seat ]
Full:     Full                          (button disabled)
Visitor:  18 seats left                 [ Sign in to reserve ]
Past:     This event is over            (no button)
```

Above the action: back link, title, date and time, location, tags, description, capacity. Organizers also see [Edit] and [Who is coming].

## S3 Sign in / sign up and S8 Verify email

```
Sign in                      Create account                  Verify your email
Email    [__________]        Display name [_________]        Enter the code we sent
Password [__________]        Email        [_________]        Code [______]
[ Sign in ]                  Password     [_________]        [ Verify ]
Create an account            [ Create account ]
```

After signing in the person returns to the screen they came from.

## S4 My RSVPs

```
| AI Meetup     Thu 7 Jan 18:00        [Cancel] |
| Book Club     Tue 12 Jan 19:00       [Cancel] |

Cancel dialog:  "Cancel your seat for AI Meetup?"   [Keep it] [Cancel my seat]
```

The same dialog is used on S2.

## S5 Concierge panel

```
+------------------------------+
| Ask the concierge        [X] |
| 1. AI Meetup, Thu 7 Jan      |
|    18:00, Library, 18 left   |
| You: book the first one      |
| +--------------------------+ |
| | Reserve AI Meetup,       | |
| | Thu 7 Jan 18:00?         | |
| | [Reserve]     [Not now]  | |
| +--------------------------+ |
| [Type a message____] [Send]  |
+------------------------------+

Cancel card:  "Cancel your seat for AI Meetup, Thu 7 Jan?"  [Cancel my seat] [Keep it]
Used card:    buttons removed, shows "Reserved", "Cancelled" or "No change"
```

Side panel on wider screens, full screen on phones.

## S6 Event form

Fields: Title, Description, Starts, Ends, Location, Tags, Capacity; [Save] [Cancel]. No delete or cancel-event action. Phone: one column.

## S7 RSVP list

```
AI Meetup: who is coming (12)
1. Display name
2. Display name
```

## Screen States

| Screen | Loading | Empty | Error |
|---|---|---|---|
| S1 | placeholders | "No upcoming events"; "No events match" + Clear filters | "Couldn't load events" + Retry |
| S2 | placeholders | "Event not found" | booking reason beside the button |
| S3, S8 | button busy | not applicable | wrong details; wrong or expired code; "Sign in again" |
| S4 | placeholders | "You have no upcoming RSVPs" + Events link | load or cancel failed + Retry |
| S5 | "Thinking..." | greeting with example questions | timeout or limit + Retry |
| S6 | button busy | not applicable | field errors; "Someone else saved this. Reload." |
| S7 | placeholders | "No one yet" | load failed + Retry |

A non-organizer opening S6 or S7 sees "Not allowed".
