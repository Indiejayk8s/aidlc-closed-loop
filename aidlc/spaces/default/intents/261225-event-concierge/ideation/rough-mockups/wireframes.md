# Wireframes: Event Concierge

Upstream: [intent-statement](../intent-capture/intent-statement.md), [scope-document](../scope-definition/scope-document.md), [intent-backlog](../scope-definition/intent-backlog.md).

Low-fidelity sketches. Plain light style, one column on phones, WCAG 2.2 AA.

## Information Architecture

| Screen | Who | Requirements |
|---|---|---|
| S1 Events | Anyone | FR-1, FR-2 |
| S2 Event detail | Anyone; booking needs sign-in | FR-1, FR-3 |
| S3 Sign in / sign up | Visitor | FR-8 |
| S4 My RSVPs | Member | FR-3, FR-4 |
| S5 Concierge panel | Member | FR-6, FR-7 |
| S6 Event form | Organizer | FR-5 |
| S7 RSVP list | Organizer | FR-5 |

FR-9 has no screen.

Every screen has a "Skip to content" link first, then the header. The concierge opens from the "Ask" button in the header.

## S1 Events

```
+--------------------------------------------------------+
| Event Concierge     Events  My RSVPs  [Ask]  [Sign in] |
+--------------------------------------------------------+
| Upcoming events                        [New event]*    |
| Search [__________]  From [____] To [____] Tag [All v] |
|                                                        |
| +----------------------------------------------------+ |
| | AI Meetup          Thu 7 Jan 18:00     12 seats left| |
| | Downtown Library   #ai                              | |
| +----------------------------------------------------+ |
| | Design Night       Sat 9 Jan 17:00     Full         | |
| +----------------------------------------------------+ |
+--------------------------------------------------------+
  * organizers only
```

States: loading placeholders; "No upcoming events"; "No events match" with Clear filters; load failed with Retry.

Accessibility: h1 "Upcoming events"; header, nav, main, footer; keyboard starts at the skip link; "Full" is text, not color alone.

## S2 Event detail

```
+--------------------------------------------------------+
| < All events                                           |
| AI Meetup                                              |
| Thu 7 Jan, 18:00-20:00 . Downtown Library . #ai        |
| Description text                                       |
| Capacity 30 . 18 seats left                            |
| [ Reserve a seat ]            [Edit]* [Who is coming]* |
+--------------------------------------------------------+
```

States: booked shows "You're going" and [Cancel]; full disables Reserve and says "Full"; visitor sees "Sign in to reserve" and returns here after; unknown event shows "Event not found"; a failed booking explains why next to the button.

Accessibility: h1 event title; main landmark; keyboard order back link, then actions; booking result is announced.

## S3 Sign in / sign up

```
+-------------------------+
| Sign in                 |
| Email     [___________] |
| Password  [___________] |
| [ Sign in ]             |
| Create an account       |
+-------------------------+
```

Sign-up adds a display name. States: wrong details, expired session ("Sign in again"), signing in.

Accessibility: h1 "Sign in"; main landmark; focus starts on Email; errors are linked to their field.

## S4 My RSVPs

```
+--------------------------------------------------------+
| My RSVPs                                               |
| AI Meetup        Thu 7 Jan 18:00            [Cancel]   |
| Book Club        Tue 12 Jan 19:00           [Cancel]   |
+--------------------------------------------------------+
```

States: "You have no upcoming RSVPs" with a link to Events; loading; load or cancel failed.

Accessibility: h1 "My RSVPs"; list markup; each Cancel button names its event.

## S5 Concierge panel

```
                         +------------------------------+
                         | Ask the concierge        [X] |
                         | You: any AI events next week?|
                         | 1. AI Meetup, Thu 18:00,     |
                         |    Library, 18 seats left    |
                         | You: book the first one      |
                         | +--------------------------+ |
                         | | Reserve AI Meetup,       | |
                         | | Thu 7 Jan 18:00?         | |
                         | | [Confirm]     [Not now]  | |
                         | +--------------------------+ |
                         | [Type a message____] [Send]  |
                         +------------------------------+
```

Typing "yes" confirms the same way. States: greeting with example questions; "Thinking..."; none found; refusal with an offer of event help; timeout or limit reached with Retry; visitor is asked to sign in. After a change, the reply states the event and new status. Full screen on phones.

Accessibility: h2 "Ask the concierge"; complementary region; focus moves to the message box on open and back to "Ask" on close; Escape closes; new replies are announced politely.

## S6 Event form (organizer)

```
+-------------------------------------+
| New event                           |
| Title        [____________________] |
| Description  [____________________] |
| Starts [______]   Ends [______]     |
| Location     [____________________] |
| Tags         [____________________] |
| Capacity     [____]                 |
| [ Save ]  [ Cancel ]                |
+-------------------------------------+
```

States: missing fields; capacity below current bookings is rejected with the reason; save failed keeps the typed values; a member who is not an organizer sees "Not allowed".

Accessibility: h1 "New event" or "Edit event"; main landmark; labels above fields; focus moves to the first error.

## S7 RSVP list (organizer)

```
+--------------------------------+
| AI Meetup: who is coming (12)  |
| 1. Display name                |
| 2. Display name                |
+--------------------------------+
```

States: "No one yet"; loading; load failed with Retry.

Accessibility: h1 with event name and count; numbered list; keyboard starts at the back link.
