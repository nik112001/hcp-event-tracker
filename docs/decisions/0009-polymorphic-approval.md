# 0009. One polymorphic Approval table (target_type + target_id)

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

Several records need sign-off with an audit trail: contracts, flags, budgets,
and probably more later. Auditors ask "who approved this, in what role, when,
and why?" and want one place to look.

## Options considered

1. **One `Approval` table with `target_type` + `target_id`** (current code).
   - Pros: one audit log for everything; adding a new approvable entity needs no schema change; easy "all approvals by Compliance this quarter" query.
   - Cons: **no foreign-key integrity**: `target_id=7` is just a number, so the DB will accept an approval for a flag that does not exist, and deleting the flag leaves an orphaned approval. `target_type` is a free string that can be misspelled.
2. **One approval table per entity** (`contract_approvals`, `flag_approvals`...).
   - Pros: real foreign keys and cascades; the DB guarantees integrity.
   - Cons: a new table per entity; the unified audit view needs a `UNION` across tables.
3. **One table with a nullable FK column per entity** (`contract_id`, `flag_id`, `budget_id`) plus a check that exactly one is set.
   - Pros: one table and real FKs.
   - Cons: a migration for every new entity; mostly-empty columns.

## Decision

Polymorphic `Approval` for v1.

## Why

The unified audit trail is the feature a compliance buyer cares about, and the
set of approvable things is still changing. We accept weaker integrity for
flexibility while the model settles.

## Consequences / when we'd revisit

- Mitigate in the service layer: validate the target exists before inserting,
  make `target_type` an enum, and never delete approved records (soft-delete).
- Revisit (move to option 3) once the approvable entities stabilise, or before
  any real customer data, since audit integrity should be guaranteed by the DB.
