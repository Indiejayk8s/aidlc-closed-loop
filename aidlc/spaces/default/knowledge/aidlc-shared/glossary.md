<!-- GENERATED from context/glossary.md by scripts/context_sync.py. Do not edit here; edit context/glossary.md and re-run the script. -->

# Glossary

> One meaning per term, used the same way by every agent, document and test.

| Term | Meaning |
|---|---|
| Member | A signed-in user in the Cognito group `member`; can browse, RSVP and chat. |
| Organizer | A signed-in user in the Cognito group `organizer`; can also create and edit events. |
| Event | A meetup with title, description, start/end time, location, topic tags and capacity. |
| RSVP | A member's reservation for one event. States: `going`, `cancelled`. |
| Capacity | Maximum `going` RSVPs for an event. A full event rejects new RSVPs (no waitlist in MVP). |
| Concierge | The AI agent behind `POST /api/v1/concierge`, using Bedrock tool use. |
| Tool call | A concierge request to run `search_events` or `manage_rsvp`; always validated and authorized server-side. |
| Confirmation | The member's explicit "yes" in the conversation; required before `manage_rsvp` changes anything. |
| Gate | An AI-DLC approval point. A person approves it in Claude Code (recorded in the AI-DLC audit); `scripts/gate_pr.sh` then opens the pull request `gate: <stage> - <summary>`. |
| BRD | Business Requirements Document, `specs/<name>/BRD.md`: the why. Business objectives `BO-n`, each with a numeric measure. |
| PRD | Product Requirements Document, `specs/<name>/PRD.md`: the what. Requirements `FR-n` (traced to `BO-n`, Given/When/Then criteria), `NFR-n` (numeric targets), journeys `J-n`, agent tools. |
| Spec | A BRD and PRD pair in `specs/<name>/`; the only input the pipeline builds from. |
| Readiness check | `scripts/spec_check.py`: deterministic check that a spec is complete, testable and traceable. Runs in the Spec intake workflow and at the start of `/spec-build`. |
| Spec build | `/spec-build <name>` in Claude Code: checks the spec, loads the context layer and starts AI-DLC from the spec. |
| Intent | One AI-DLC piece of work (feature, bugfix, security patch) with its own artifacts and audit trail. |
| Unit | An AI-DLC Construction slice built and tested on its own. |
| Epic / story | BMad planning units: an epic is an independently working capability; a story is verifiable end to end. |
| Finding | A production signal: a CloudWatch alarm named `aidlc-closed-loop-*` in ALARM, or a GuardDuty finding. |
| Closed loop | Finding → GitHub issue → AI-DLC fix → lesson in `context/lessons.md` → every agent reads it. |
| Fingerprint | Stable ID of a finding; repeats add a comment to the open issue instead of a new issue. |
| Context layer | The `context/` folder: the single source of truth every agent reads. |
