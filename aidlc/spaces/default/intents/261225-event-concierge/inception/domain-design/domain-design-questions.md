# Domain Design Questions: Event Concierge

## Q1. [architect] Events and bookings

The capacity limit ties each booking to its event: reserving, cancelling and lowering capacity must never oversell a seat. How should this be divided?

A. One Events component owns both events and RSVPs; the Concierge is separate and uses it (Recommended: one owner keeps the seat count correct)
B. Separate Events and Bookings components that coordinate on every seat change
X. Other (please specify)

[Answer]: A

## Q2. [architect] Concierge confirmation

How should the server know that a booking change was really confirmed?

A. It records the proposed action when the card is shown; a confirmation acts once on that record only (Recommended)
B. It reads the chat transcript and judges whether the member confirmed
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
