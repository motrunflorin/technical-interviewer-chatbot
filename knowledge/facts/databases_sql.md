# Databases and SQL

## Relational basics

- Tables store rows with a defined schema.
- Primary keys uniquely identify rows.
- Foreign keys preserve relationships.
- Constraints protect data quality.
- Joins combine related tables.
- Aggregations summarize groups of rows.

## Query concepts

- `WHERE` filters rows before grouping.
- `HAVING` filters groups after aggregation.
- Indexes speed reads by maintaining searchable structures.
- Indexes also add storage cost and slow writes.
- Composite-index column order matters.
- Query plans reveal scans, joins, estimates, and index usage.

## Normalization

- First normal form removes repeating groups.
- Second normal form removes partial dependency on a composite key.
- Third normal form removes transitive dependency.
- Denormalization may improve reads but increases update complexity.

## Transactions

- Atomicity means all operations succeed or none do.
- Consistency preserves defined rules.
- Isolation controls interaction between concurrent transactions.
- Durability preserves committed data.
- Common anomalies include dirty reads, non-repeatable reads, and phantom reads.
- Deadlocks require retry logic and careful access order.

## NoSQL

- Document stores suit flexible records.
- Key-value stores suit fast direct lookup.
- Wide-column stores suit large distributed datasets.
- Graph databases suit relationship-heavy queries.
- Choose based on access patterns, consistency needs, and operational constraints.

## Interview signals

- A junior candidate should write joins and explain keys.
- A mid-level candidate should analyze indexes and transactions.
- A senior candidate should discuss partitioning, replication, consistency, and migration.
