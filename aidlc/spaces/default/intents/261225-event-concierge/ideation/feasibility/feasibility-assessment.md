# Feasibility Assessment: Event Concierge

Upstream: [intent-statement](../intent-capture/intent-statement.md).

## Verdict

Feasible, with two items to prove early: calling the AI model from this AWS account, and completing the pipeline prerequisites.

## What is being built

The included capabilities, from `specs/event-concierge/BRD.md` (scope) and `PRD.md`:

- Browse upcoming events and view details
- Reserve and cancel a seat, limited by capacity
- Ask an AI concierge about events, and let it reserve or cancel only after the member confirms
- Organizers create and edit events and see who is coming
- Sign-in for members and organizers

## Technical Viability

| Area | Assessment |
|---|---|
| Web, API, data and sign-in | Standard serverless services already fixed by the shared context layer; low risk at demo scale (50 members, 200 events, 10 concurrent users) |
| AI concierge | Claude Haiku 4.5 and 5.5 inference profiles are listed in us-east-2; no call has been made yet. US regions only, through the `us.` profile |
| Closed loop | Code is provided in the repository; its AWS stack was not found and is to be deployed before the first staging deploy |
| Pipeline | The bootstrap stack and `AWS_DEPLOY_ROLE_ARN` exist; `STAGING_TEST_TOKEN` is not set |
| Cost | 20 USD monthly budget alert; AWS Free plan, so no GuardDuty. The estimate is not yet calculated |

## Success Measures Carried Forward

Besides BO-1 to BO-4, `BRD.md` states two safety and quality measures that the intent statement omits: no RSVP is changed without the member's explicit confirmation, and fewer than 5% of normal event questions are refused. `PRD.md` sets both as NFR-5 and FR-7 targets, so requirements must carry them.

## Compliance

No regulatory regime applies beyond ordinary care for email address and display name. Chat transcripts are deleted after 7 days.
