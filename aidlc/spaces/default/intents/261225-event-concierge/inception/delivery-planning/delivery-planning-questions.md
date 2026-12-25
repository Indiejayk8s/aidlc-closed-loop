# Delivery Planning Questions

Already settled and not asked: the thin end-to-end slice goes first (team rule), and the four units depend on each other in one chain, so nothing runs in parallel. A Bolt is one build pass over a piece of the work, ending in something that runs.

## Q1. [Size] How big should each Bolt be?
A. One per unit: four Bolts (recommended)
B. Join the last two units: three Bolts
X. Other (please specify)

[Answer]: A

## Q2. [Risk] What worries you most, so the first Bolt tackles it at the start?
A. What the AWS account may block: the us-east-1 firewall and access to the AI model (recommended)
B. The concierge doing something it should not
C. Monthly cost
X. Other (please specify)

[Answer]: A

## Q3. [Your steps] When will you set up the parts only you can do (the GitHub token and the findings stack in us-east-2)?
A. Before the last Bolt, when it is needed (recommended)
B. Before the first Bolt
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- Four Bolts, one per unit, in the order first slice, events and bookings, concierge, findings loop.
- The first Bolt starts by trying the us-east-1 firewall and access to the AI model.
- You set up the GitHub token and findings stack before the last Bolt.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
