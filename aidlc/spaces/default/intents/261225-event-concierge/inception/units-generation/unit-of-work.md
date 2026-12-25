# Units of Work: Event Concierge

Upstream: [components](../domain-design/components.md), [decisions](../domain-design/decisions.md), [requirements](../requirements-analysis/requirements.md), [stories](../user-stories/stories.md), [mockups](../refined-mockups/mockups.md), [interaction-spec](../refined-mockups/interaction-spec.md).

## Units

| Unit ID | Directory | Kind | Deployment | Size |
|---|---|---|---|---|
| U1 | u1-first-slice | service | shared app stack | XL |
| U2 | u2-events-bookings | service | shared app stack | L |
| U3 | u3-concierge | service | shared app stack | L |
| U4 | u4-findings-loop | service | shared app stack | M |

Each unit carries its own screens, API and infrastructure changes. Code lives in `app/web`, `app/api`, `infra/app` and `tests/`. Everything deploys to us-east-2 except the CloudFront firewall.

## U1: First slice

**Screens and API**
- Sign-up, email verification, sign-in and out (S3, S8, header); event list and detail (S1, S2); reserve; seeded events.
- A concierge panel (S5) that answers event questions with `search_events`, covering all of US6.1 (AC6.1.1 to AC6.1.6). It cannot change bookings.

**Safeguards the live model endpoint needs from the first deploy**
- Output token cap (1,000), per-member request limit, message length limit, at most 5 tool turns, 30 s timeout. Limit values are set by configuration.
- Scope refusal for off-topic and harmful requests; no system prompt disclosure; event text treated as data; for a booking request it asks which event and says confirmation is needed.

**Pipeline and tests**
- Passes every existing case in `tests/ai-security/promptfooconfig.yaml` (`message` in, `reply` out, including the refusal wording), and adds the `search_events` misuse case.
- Owns the staging test member and the sign-in flow `tests/ai-security/get-test-token.sh` uses, so the operator can set `STAGING_TEST_TOKEN`.
- Puts the web build into the signed artifact; both the staging and production jobs publish it, with sign-in settings supplied at deploy time.
- One end-to-end test of the slice.

**Infrastructure**
- The app stack (`infra/app/template.yaml`), web hosting, throttling, access control.
- **Firewall**: the CloudFront web ACL (AWS managed rules and a rate rule) is created directly in us-east-1 through the WAF service, not CloudFormation, and attached to the distribution. Any deploy-role permission it needs extends `infra/bootstrap`. This is tried first; if the account refuses, work stops and the person decides.
- Alarms: API 5xx, Lambda errors, p95 latency.
- Proves model access in us-east-2 early.

**Components**: WebApp, Events, Concierge (questions), AccessControl.

## U2: Events and bookings

- Cancel a seat (S2), filters and search (S1), My RSVPs (S4) and the cancel dialog, event form (S6), RSVP list (S7), organizer role checks.
- Playwright and axe tests for J-2 and J-3.
- **Components**: Events, AccessControl, WebApp.

## U3: Concierge booking

- Proposals, the confirmation card, booking and cancelling after confirmation on S5, refusals about other members, a check that history (written from U1) expires after 7 days, `manage_rsvp` misuse tests.
- Emits the refusal metric; adds the refusal-spike and Bedrock-throttle alarms.
- Playwright and axe tests for J-1 (including the 60 second timing) and J-4.
- **Components**: Concierge, WebApp.

## U4: Findings loop

- The WAF blocked-spike alarm: defined in us-east-1, where the numbers are published, with its events forwarded to the closed loop in us-east-2. If the account refuses, work stops and the person decides.
- A check that each app alarm, when fired, opens one issue.
- Extends `ops/feedback/handler.py`, with a test, so the refusal alarm is filed as a security issue.
- **Components**: FindingsRouter (already built; not rebuilt).
- Needs the closed-loop stack deployed in us-east-2 by the operator.
