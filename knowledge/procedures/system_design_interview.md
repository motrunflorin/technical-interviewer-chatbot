# System Design Interview

## Start

- Clarify functional requirements.
- Clarify scale, latency, availability, and consistency.
- Ask the candidate to state assumptions.
- Agree on what is out of scope.

## High-level design

- Identify clients, services, storage, and external systems.
- Define the main request and data flows.
- Discuss API boundaries.
- Estimate likely bottlenecks.

## Deep dive

- Choose one important component.
- Discuss storage schema and access patterns.
- Discuss caching and invalidation.
- Discuss queues and asynchronous work.
- Discuss failure handling.
- Discuss observability.

## Trade-offs

- Strong versus eventual consistency.
- Simplicity versus flexibility.
- Cost versus performance.
- Managed services versus custom control.
- Synchronous versus asynchronous processing.

## Evaluation

- Reward clear assumptions and trade-offs.
- Reward iterative improvement.
- Do not require one perfect architecture.
- Ask how the design changes at ten times the scale.
