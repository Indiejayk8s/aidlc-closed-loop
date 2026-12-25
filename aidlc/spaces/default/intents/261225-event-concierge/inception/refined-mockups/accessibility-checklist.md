# Accessibility Checklist

Upstream: [mockups](mockups.md), [wireframes](../../ideation/rough-mockups/wireframes.md), [user-flow](../../ideation/rough-mockups/user-flow.md), [stories](../user-stories/stories.md), [requirements](../requirements-analysis/requirements.md), [team-practices](../practices-discovery/team-practices.md).

Target: WCAG 2.2 AA (NFR-4).

## Automated (Playwright with axe on J-1 to J-4)

- [ ] 0 serious or critical violations on every journey screen.

## Keyboard

- [ ] "Skip to content" is first; every action works without a mouse.
- [ ] Focus is visible and is not hidden behind the header or panel.
- [ ] Dialog and phone panel keep focus inside, close on Escape and return focus.

## Screen Reader

- [ ] One h1 per screen; header, nav and main landmarks.
- [ ] Booking results, filter results, form errors and concierge replies are announced.
- [ ] Each Cancel button names its event.
- [ ] Page language and a title per screen.

## Visual

- [ ] Text contrast 4.5:1, controls 3:1; status never by colour alone.
- [ ] Works at 320px wide and 200% zoom.
- [ ] Targets at least 24 by 24px (design uses 44).

## Forms and Sign-in

- [ ] Visible labels; errors linked to their field.
- [ ] Sign-in and code fields allow paste and password managers.
