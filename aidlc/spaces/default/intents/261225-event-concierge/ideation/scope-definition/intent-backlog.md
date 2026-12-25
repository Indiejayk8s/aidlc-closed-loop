# Intent Backlog: Event Concierge

Upstream: [intent-statement](../intent-capture/intent-statement.md), [feasibility-assessment](../feasibility/feasibility-assessment.md), [constraint-register](../feasibility/constraint-register.md).

Order is dependency first, starting with a thin working slice.

| Order | Proto-unit | Requirements | Priority | Depends on | Proves |
|---|---|---|---|---|---|
| 1 | Thin slice: sign-in, browse, reserve, deployed; one real AI model call | FR-8, FR-1, part of FR-3 | Must | Pipeline prerequisites | Deployment works and the model can be called (risk R1) |
| 2 | Full RSVP and My RSVPs | FR-3, FR-4 | Must | 1 | Capacity rules |
| 3 | Concierge: answer, then act with confirmation | FR-6, FR-7 | Must | 1, 2 | Agent safety |
| 4 | Organizer management | FR-5 | Must | 1 | Attendance accuracy |
| 5 | Search and filter | FR-2 | Should | 1 | Nothing new; first to cut |
| 6 | Alarms feeding the closed loop | FR-9 | Must | 1, 3 | Findings become issues |

Security controls and tests are part of each proto-unit, not a later item.
