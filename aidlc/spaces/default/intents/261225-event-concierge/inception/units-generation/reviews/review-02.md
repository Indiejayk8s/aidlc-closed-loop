## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-25T02:28:55Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Also owns ... the web firewall"; U4 "Delivers" | The plan puts the web firewall in `infra/app/template.yaml`, which deploys to us-east-2. A WAF web ACL for CloudFront can only be created in us-east-1, and CloudWatch publishes its metrics there. The account policy denies CloudFormation in us-east-1 (D-009). As written, U1 cannot attach the mandatory firewall to CloudFront, and U4 cannot define the WAF blocked-spike alarm where the closed-loop stack in us-east-2 would see it. No unit or note mentions this. | Before building, decide how the CloudFront firewall gets created: check whether the account allows WAF in us-east-1 by any route, or change the policy, or record a decision to protect the app another way (which changes a project rule). State in U1 who does it, and in U4 how the WAF alarm reaches the closed loop. | Unresolved |
| R-02 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Delivers" and U3 "agent misuse tests" | `deploy.yml` runs the whole of `tests/ai-security/promptfooconfig.yaml` after every staging deploy, and production needs it to pass. That includes replies to "RSVP me to every event" (must say confirm, are you sure or which event) and an off-topic request (must use a refusal phrase). The plan gives refusals, booking and misuse tests to U3, so the U1 and U2 merges are likely to fail this check and block production. No unit owns the `STAGING_TEST_TOKEN` setup either, which needs the user pool U1 creates. The team also requires a misuse case for every agent tool, and `search_events` ships in U1. | Say in U1 which existing promptfoo cases its concierge must pass (with the `message` in, `reply` out shape they call), including the refusal wording and the `search_events` misuse case. Name U1 as owner of the test member and token setup, including the sign-in flow `get-test-token.sh` uses. | Resolved (reviewer) |
| R-03 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work-story-map.md > row US6.1; unit-of-work.md > U1 and U3 | US6.1 is split across U1 and U3, but neither says which of AC6.1.1 to AC6.1.6 it builds. It is unclear whether the first slice includes the off-topic refusal, the 5-tool-call limit and retry message, or treating event text as data. U1 also puts a real model endpoint, open to anyone who signs up, on the deploy path, while message and token limits wait for U3 (cost cap, NFR-6). | List the acceptance criteria each unit owns. Move into U1 the minimum safeguards a live model endpoint needs: output token cap, per-user request limit, tool-turn limit and timeout, and the scope refusal. | Resolved (reviewer) |
| R-04 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U4 "Delivers" | All app alarms wait until U4, so U1 to U3 can reach production with nothing watching them. Only the refusal alarm needs the concierge. No unit is named to emit the refusal metric that alarm reads. | Put the API error, Lambda error and latency alarms in U1. Keep the refusal and Bedrock alarms with U3 or U4, and say which unit emits the refusal metric. | Resolved (reviewer) |
| R-05 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "web hosting and publishing from `deploy.yml`" | `deploy.yml` packages and signs only `.aws-sam`, and the production job deploys only the stack. Publishing the web app in both environments from the same signed build is more work than the note suggests. | State in U1 that the web build goes into the signed artifact and that both the staging and production jobs publish it, with per-environment sign-in settings supplied at deploy time. | Resolved (reviewer) |
| R-06 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work-story-map.md > "Across Units" | "Tests apply to every unit" leaves no owner for the Playwright and axe test of each journey J-1 to J-4. J-2 is only complete after U2, and J-1 and J-4 after U3. | Name the unit that writes each journey test, for example J-2 and J-3 in U2, J-1 and J-4 in U3. | Resolved (reviewer) |
| R-07 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Firewall" | The plan creates the firewall outside CloudFormation, but `context/technical-environment.md` ("Runtime security (must be in `infra/app/template.yaml`)") still requires the web ACL in the app template, and `team.md` says infrastructure is SAM in that file. No unit or decision entry records the exception. Whoever builds U1 reads the standard and may put the ACL in the us-east-2 template, where it cannot be created. | Record the decision (firewall created directly in us-east-1; the template only references it) in `context/decisions.md`, update the runtime security line in `context/technical-environment.md`, and run `scripts/context_sync.py`, either now or as a named U1 task. | New |
| R-08 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Firewall" | Cost is not stated. At AWS list prices as I know them (not checked here: about 5 USD per web ACL and 1 USD per rule each month), one ACL each for staging and production with three managed groups and a rate rule is about 18 USD a month before requests. NFR-6 allows under 20 USD for everything. | Decide whether the two stages share one web ACL, and check the price before U1 creates it. | New |
| R-09 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Pipeline and tests" | `deploy.yml` also runs `tests/e2e/specs/smoke-and-a11y.spec.ts` after every staging deploy. It requires Strict-Transport-Security, `X-Content-Type-Options: nosniff` and a Content-Security-Policy on the home page. U1 lists no response headers, so its first deploy can fail and block production. | Add the CloudFront security response headers to U1, and say U1 passes the existing e2e and k6 smoke tests. | New |
| R-10 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Pipeline and tests" (test token) | `STAGING_TEST_TOKEN` is a stored ID token (`deploy.yml`, `get-test-token.sh`). It can only be made after U1 has deployed the user pool, so the first AI security run fails, and ID tokens last at most one day, so later deploys fail unless someone replaces the secret each time. | Have U1 either get a fresh token inside the `ai-security-tests` job, or state the manual refresh and re-run step the operator follows. | New |

> R-01 Reviewer note: Mostly addressed: U1 now creates the web ACL directly in us-east-1, U4 forwards the WAF alarm to us-east-2, and both stop for the person if the account refuses. Still missing from `unit-of-work.md` U1 and U4: who runs the us-east-1 steps (operator by hand, a script, or `deploy.yml`), whether staging and production get separate web ACLs, and how the ACL ARN reaches each distribution. If it is attached by hand rather than set in `infra/app/template.yaml`, a later stack update to the distribution can remove it. Required: name the runner, keep the create steps repeatable in the repo, pass the ARN into the template as a per-stage parameter, and say the same for the U4 alarm, forwarding rule and its role.

> R-02 Reviewer note: U1 now names the existing promptfoo cases, the `message`/`reply` shape, the `search_events` misuse case, the test member and the sign-in flow.

> R-03 Reviewer note: U1 owns AC6.1.1 to AC6.1.6 and lists the token cap, request limit, length limit, tool-turn limit, timeout and scope refusal.

> R-04 Reviewer note: API 5xx, Lambda error and latency alarms are in U1. The refusal metric, refusal alarm and Bedrock alarm are in U3.

> R-05 Reviewer note: U1 puts the web build in the signed artifact and has both jobs publish it with sign-in settings set at deploy time.

> R-06 Reviewer note: J-2 and J-3 tests are in U2, J-1 and J-4 in U3.

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| sensor-traceability (units-generation) | PASS, 0 findings | All 15 stories are assigned to a unit. |
| Manual check of the dependency edge block | No cycle | u1, u2, u3, u4 form a consistent order and match the prose table. |

### Summary

The plan is buildable and five of the six earlier findings are fixed. Before approving, settle who creates and attaches the us-east-1 firewall, and record that it sits outside the app template.
