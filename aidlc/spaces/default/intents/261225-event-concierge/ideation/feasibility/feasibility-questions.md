# Feasibility Questions: Event Concierge

Already settled by the shared context layer, so not asked: the technology stack, the allowed AWS services, the region (us-east-2) and the 20 USD monthly budget alert.

Checked on the repository and AWS account on 2026-12-24: the `aidlc-closed-loop-bootstrap` stack exists; no closed-loop feedback stack was found; the `STAGING_TEST_TOKEN` secret is not set; Claude Haiku 4.5 and 5.5 inference profiles are listed in us-east-2 (invoking them was not tried).

## Q1. [product] Regulation and privacy

Do any regulatory or compliance rules apply? The app stores only email address and display name.

A. None beyond ordinary care for that personal data: a demonstration with a small group (Recommended)
B. GDPR applies, for example because members are in the EU or UK
C. Another regime or a data residency rule (say which)
D. Not yet defined
X. Other (please specify)

[Answer]: A

## Q2. [product] Timeline

Is there a date this has to be done by?

A. No fixed date; finish when the gates pass (Recommended)
B. Within a week
C. Within a month
D. Not yet defined
X. Other (please specify)

[Answer]: A

## Q3. [operations] AWS account plan

Which plan is the AWS account on? GuardDuty is only used on a Paid plan.

A. Free plan: build without GuardDuty (Recommended if you are unsure)
B. Paid plan: include GuardDuty
C. Not yet defined
X. Other (please specify)

[Answer]: A

## Q4. [operations] Closed-loop stack

The stack that turns alarms into GitHub issues was not found. When should it be deployed?

A. Before the app's first staging deploy, by you, following the runbook (Recommended)
B. After the app is live
C. It exists under another name or account (say which)
X. Other (please specify)

[Answer]: A

## Q5. [operations] Where the AI model runs

The listed Haiku profiles are cross-region (`us.` and `global.`), so a request may be processed outside us-east-2. The account's policy already blocks some things in us-east-1. Which is acceptable?

A. US regions only (`us.` profile), tested by a real call early in Construction (Recommended)
B. Any region (`global.` profile)
C. us-east-2 only, even if that rules out these models
D. Not yet defined
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
