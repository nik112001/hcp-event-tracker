# 0006. Separate CostAllocation table for per-HCP splits

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

Costs arrive per receipt (one $3,375 dinner bill) but Open Payments is reported
per HCP by NPI ($125 to each of 27 doctors). We need to know, for any HCP, the
total value they received, by nature of payment, across all events.

## Options considered

1. **`CostAllocation` table**: one row per (cost line, HCP, amount).
   - Pros: "total per NPI" is a simple `SUM ... GROUP BY`; foreign keys guarantee every allocation points at a real HCP; each split is individually auditable.
   - Cons: more rows (27 for one dinner); more joins; must check that allocations sum to the line amount.
2. **JSON column on `CostLine`** (e.g. `{"9000000001": "125.00", ...}`).
   - Pros: one row per receipt; easy to write.
   - Cons: no foreign keys, so a typo'd NPI is accepted silently; per-HCP totals mean parsing JSON in every row; JSON querying differs between SQLite and Postgres.
3. **Compute splits on the fly** (line amount / headcount) without storing them.
   - Pros: no extra data.
   - Cons: breaks for unequal splits (speaker travel, someone who skipped dinner); history changes if attendance is edited later.

## Decision

A dedicated `CostAllocation` table with nullable `attendee_id` / `speaker_id`.

## Why

The per-HCP number is the legally reported figure, so it must be stored,
queryable, and tied to a real person by foreign key. This is the core
compliance feature of the product.

## Consequences / when we'd revisit

- "Exactly one of attendee_id / speaker_id" is only a comment today; add a
  `CheckConstraint` (see best-practices-gaps.md).
- "Allocations sum to line amount" is enforced by a test, not the app; add
  service-level validation when allocations become editable.
