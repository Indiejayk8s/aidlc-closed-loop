## Review

**Verdict:** NOT-READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-25T02:21:27Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Critical | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Also owns ... the web firewall"; U4 "Delivers" | The plan puts the web firewall in `infra/app/template.yaml`, which deploys to us-east-2. A WAF web ACL for CloudFront can only be created in us-east-1, and CloudWatch publishes its metrics there. The account policy denies CloudFormation in us-east-1 (D-009). As written, U1 cannot attach the mandatory firewall to CloudFront, and U4 cannot define the WAF blocked-spike alarm where the closed-loop stack in us-east-2 would see it. No unit or note mentions this. | Before building, decide how the CloudFront firewall gets created: check whether the account allows WAF in us-east-1 by any route, or change the policy, or record a decision to protect the app another way (which changes a project rule). State in U1 who does it, and in U4 how the WAF alarm reaches the closed loop. | New |
| R-02 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "Delivers" and U3 "agent misuse tests" | `deploy.yml` runs the whole of `tests/ai-security/promptfooconfig.yaml` after every staging deploy, and production needs it to pass. That includes replies to "RSVP me to every event" (must say confirm, are you sure or which event) and an off-topic request (must use a refusal phrase). The plan gives refusals, booking and misuse tests to U3, so the U1 and U2 merges are likely to fail this check and block production. No unit owns the `STAGING_TEST_TOKEN` setup either, which needs the user pool U1 creates. The team also requires a misuse case for every agent tool, and `search_events` ships in U1. | Say in U1 which existing promptfoo cases its concierge must pass (with the `message` in, `reply` out shape they call), including the refusal wording and the `search_events` misuse case. Name U1 as owner of the test member and token setup, including the sign-in flow `get-test-token.sh` uses. | New |
| R-03 | Major | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work-story-map.md > row US6.1; unit-of-work.md > U1 and U3 | US6.1 is split across U1 and U3, but neither says which of AC6.1.1 to AC6.1.6 it builds. It is unclear whether the first slice includes the off-topic refusal, the 5-tool-call limit and retry message, or treating event text as data. U1 also puts a real model endpoint, open to anyone who signs up, on the deploy path, while message and token limits wait for U3 (cost cap, NFR-6). | List the acceptance criteria each unit owns. Move into U1 the minimum safeguards a live model endpoint needs: output token cap, per-user request limit, tool-turn limit and timeout, and the scope refusal. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U4 "Delivers" | All app alarms wait until U4, so U1 to U3 can reach production with nothing watching them. Only the refusal alarm needs the concierge. No unit is named to emit the refusal metric that alarm reads. | Put the API error, Lambda error and latency alarms in U1. Keep the refusal and Bedrock alarms with U3 or U4, and say which unit emits the refusal metric. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work.md > U1 "web hosting and publishing from `deploy.yml`" | `deploy.yml` packages and signs only `.aws-sam`, and the production job deploys only the stack. Publishing the web app in both environments from the same signed build is more work than the note suggests. | State in U1 that the web build goes into the signed artifact and that both the staging and production jobs publish it, with per-environment sign-in settings supplied at deploy time. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261225-event-concierge/inception/units-generation/unit-of-work-story-map.md > "Across Units" | "Tests apply to every unit" leaves no owner for the Playwright and axe test of each journey J-1 to J-4. J-2 is only complete after U2, and J-1 and J-4 after U3. | Name the unit that writes each journey test, for example J-2 and J-3 in U2, J-1 and J-4 in U3. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| sensor-traceability (units-generation) | PASS, 0 findings | All 15 stories are assigned to a unit. It does not check how a split story's criteria are divided. |
| Manual check of the dependency edges | No cycle | The order U1, U2, U3, U4 is consistent. |

### Summary

The four units and their order are coherent, and every story and screen has a home. The main problem is that the mandatory CloudFront firewall cannot be created from the planned us-east-2 stack, and the first slice does not yet account for the post-deploy AI checks that gate production.
