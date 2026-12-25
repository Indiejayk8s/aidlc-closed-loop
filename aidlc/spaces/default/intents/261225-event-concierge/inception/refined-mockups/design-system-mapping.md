# Design System Mapping

Upstream: [mockups](mockups.md), [wireframes](../../ideation/rough-mockups/wireframes.md), [user-flow](../../ideation/rough-mockups/user-flow.md), [stories](../user-stories/stories.md), [requirements](../requirements-analysis/requirements.md), [team-practices](../practices-discovery/team-practices.md).

No existing design system. Plain CSS with a few components of our own over native HTML.

## Components

| Component | Built on | Used on |
|---|---|---|
| Button | `button` | all screens |
| Field | `label` + `input`, `textarea`, `select` | S1, S3, S6, S8 |
| EventCard | `article` with a link | S1 |
| ConfirmDialog | `dialog` | S2, S4 |
| ConciergePanel | `aside` (wider), `dialog` (phone) | S5 |
| ConfirmationCard | `section` with two buttons | S5 |
| StatusMessage | live region | all screens |

## Tokens

| Token | Value |
|---|---|
| Text / background | #1a1a1a on #ffffff |
| Muted text | #555555 |
| Primary action | #0b5cad with white text |
| Error | #b00020, always with text |
| Focus ring | 3px solid #0b5cad with 2px offset |
| Font | system font, 16px base |
| Spacing | 4, 8, 16, 24, 32px |
| Minimum target | 44 by 44px |
| Breakpoint | 768px |
