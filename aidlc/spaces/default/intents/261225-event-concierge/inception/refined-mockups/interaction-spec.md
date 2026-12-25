# Interaction Specification

Upstream: [mockups](mockups.md), [wireframes](../../ideation/rough-mockups/wireframes.md), [user-flow](../../ideation/rough-mockups/user-flow.md), [stories](../user-stories/stories.md), [requirements](../requirements-analysis/requirements.md), [team-practices](../practices-discovery/team-practices.md).

## Confirmation Card

| Field | Value |
|---|---|
| Component | ConfirmationCard |
| Description | Asks the member to confirm one reserve or cancel in the chat |
| Category | feedback |

| State | Description | Trigger |
|---|---|---|
| active | both buttons enabled | concierge proposes a change |
| working | buttons disabled, "Working..." | button pressed or "yes" typed |
| done | "Reserved" or "Cancelled" | server succeeds |
| failed | reason: full, already going, nothing to cancel, event started | server rejects |
| retired | "No change" | decline, any other message, or a newer card |

Only the latest card can be active. Pressing a button counts as the member's confirmation. Focus stays in the panel; the result is announced.

## Booking Button

States: idle, busy (disabled, so a second press does nothing), success ("You're going", announced), failed (reason beside the button). Visitor press goes to sign-in and returns.

## Cancel Dialog

Native `dialog`. Focus starts on "Keep it"; Escape keeps the seat; focus returns to the button that opened it, or to the list heading if the row is gone.

## Concierge Panel

- Opens from "Ask"; focus moves to the message box; Escape or X closes and returns focus to "Ask".
- Enter sends; Send is disabled while empty or while a reply is pending.
- The conversation lives only for the browser session.
- Signed out: the panel shows "Sign in to use the concierge".
- On phones it is a modal full screen with focus kept inside; on wider screens it is a non-modal side panel.

## Filters and Forms

- Filters apply on change; keyword applies on Enter or the Search button.
- Forms validate on save; focus moves to the first error; typed values are kept.
- Session expiry during an action leads to sign-in and back to the same screen; the action is not repeated automatically.

## Responsive Behaviour

| Layout | Behaviour |
|---|---|
| phone (under 768px) | one column, header menu, filters behind a button, panel full screen |
| wider | header links shown, filters in a row, panel at the side |
