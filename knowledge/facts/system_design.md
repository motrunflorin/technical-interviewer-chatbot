# System Design

## Requirements first

- Clarify users, traffic, data volume, latency, and availability.
- Separate functional from non-functional requirements.
- Identify read/write patterns.
- State assumptions explicitly.
- Define what is out of scope.

## Main building blocks

- Load balancers distribute requests.
- Stateless services scale horizontally.
- Databases persist structured data.
- Caches reduce repeated work and latency.
- Queues decouple producers from consumers.
- Object storage handles large files.
- CDNs serve static content near users.

## Reliability

- Replication reduces single-node failure.
- Health checks detect unavailable instances.
- Timeouts prevent indefinite waiting.
- Retries require backoff and idempotency.
- Circuit breakers reduce cascading failure.
- Graceful degradation preserves core functionality.

## Data and consistency

- Strong consistency gives immediate agreement.
- Eventual consistency allows temporary differences.
- Partitioning spreads data across nodes.
- Replication copies data for availability and reads.
- Transactions preserve multi-step correctness.
- Schema evolution requires backward-compatible changes.

## Observability

- Logs explain discrete events.
- Metrics show numerical trends.
- Traces follow work across services.
- Alerts should connect to actionable conditions.
- Correlation IDs connect related operations.

## Interview signals

- A junior candidate should identify basic components.
- A mid-level candidate should explain scaling and failure handling.
- A senior candidate should discuss trade-offs, bottlenecks, consistency, and operations.
