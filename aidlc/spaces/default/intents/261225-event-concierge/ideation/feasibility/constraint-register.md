# Constraint Register: Event Concierge

Upstream: [intent-statement](../intent-capture/intent-statement.md).

| ID | Type | Constraint | Source |
|---|---|---|---|
| C-01 | Technical | Only the services and technology in `context/technical-environment.md` | BRD, context |
| C-02 | Technical | Region us-east-2 | D-009 |
| C-03 | Technical | AI model requests stay in US regions (`us.` profile) | Feasibility Q5 |
| C-04 | Technical | No GuardDuty: the AWS account is on the Free plan | Feasibility Q3 |
| C-05 | Financial | Stay within Free Tier credits; budget alert at 20 USD a month | BRD, NFR-6 |
| C-06 | Organizational | A person approves every stage and every production release | D-005, D-008 |
| C-07 | Organizational | No fixed deadline | Feasibility Q2 |
| C-08 | Regulatory | None beyond ordinary care for email address and display name | Feasibility Q1 |
| C-09 | Data | Store no other personal data; delete transcripts after 7 days | NFR-7 |
| C-10 | Scale | Up to 50 members, 200 events, 10 concurrent users | BRD |
