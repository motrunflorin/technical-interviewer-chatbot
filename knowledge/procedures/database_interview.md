# Database Interview

## Junior questions

- Explain primary and foreign keys.
- Write a simple join.
- Explain `WHERE` versus `HAVING`.
- Explain why an index helps.
- Describe a transaction.

## Mid-level questions

- Diagnose a slow query.
- Explain composite indexes.
- Compare normalization and denormalization.
- Explain isolation levels.
- Discuss deadlocks and retries.
- Compare relational and document databases.

## Senior questions

- Design partitioning for a growing table.
- Discuss read replicas and consistency.
- Plan a zero-downtime schema change.
- Handle a write-heavy workload.
- Design backup and recovery.
- Discuss multi-region trade-offs.

## Evaluation signals

- Look for access-pattern reasoning.
- Look for query-plan awareness.
- Look for correctness under concurrency.
- Look for operational concerns.
- Do not accept “add an index” without explaining which index and why.

## Follow-ups

- What changes when writes dominate?
- How would you verify the improvement?
- What failure mode worries you most?
