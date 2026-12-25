# Unit Dependencies

Upstream: [units](unit-of-work.md), [components](../domain-design/components.md), [decisions](../domain-design/decisions.md), [requirements](../requirements-analysis/requirements.md), [stories](../user-stories/stories.md).

## Edges

| Unit | Depends on | Why |
|---|---|---|
| u1-first-slice | nothing | creates the stack, sign-in and the read-only concierge |
| u2-events-bookings | u1-first-slice | extends Events and the screens |
| u3-concierge | u1-first-slice, u2-events-bookings | confirms bookings and cancellations through Events |
| u4-findings-loop | u1-first-slice, u3-concierge | needs the firewall and every app alarm |

```yaml
units:
  - name: u1-first-slice
    kind: service
    depends_on: []
  - name: u2-events-bookings
    kind: service
    depends_on: [u1-first-slice]
  - name: u3-concierge
    kind: service
    depends_on: [u1-first-slice, u2-events-bookings]
  - name: u4-findings-loop
    kind: service
    depends_on: [u1-first-slice, u3-concierge]
```

## Integration Points

- REST API between the web app and Events and Concierge.
- Concierge calls Events for search, reserve and cancel.
- Shared DynamoDB table and app stack.
- CloudFront distribution (us-east-2 stack) uses the web ACL in us-east-1.
- Alarms to the existing closed-loop function through EventBridge.

## Parallel Work

None: the edges form one chain. U1 is the integrated slice and runs on its own, with seeded events.
