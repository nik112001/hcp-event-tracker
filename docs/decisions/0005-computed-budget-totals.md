# 0005. Compute budget totals instead of storing them

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

The event budget view shows original, estimated, actual and remaining. The
estimated and actual numbers change every time a cost line is added, edited, or
converted from an estimate to an invoice.

## Options considered

1. **Store only `original_amount`; compute the rest** (`summarize_budget()` in `budget.py`).
   - Pros: one source of truth (the cost lines); totals can never drift; the rule lives in one tested function.
   - Cons: recomputed on every read; slower if an event has thousands of lines or we total across many events.
2. **Store all four totals on `Budget`**, updating them on every cost-line change.
   - Pros: instant reads; easy to query "all events over budget".
   - Cons: every write path must remember to update totals; one missed path and the numbers are wrong with no error.
3. **Database view or trigger** computing totals in SQL.
   - Pros: always consistent; fast reporting queries.
   - Cons: logic hidden in the DB; differs between SQLite and Postgres; harder to test and explain.

## Decision

Store only the approved amount; compute estimated/actual/remaining on read.

## Why

For a compliance customer, a budget report that disagrees with its own line
items destroys trust in the tool. Computing from lines makes that impossible.
At one event with a dozen lines, performance is irrelevant.

## Consequences / when we'd revisit

- The "same line moves from estimate to actual" convention is documented in
  `budget.py` and tested.
- Revisit when a portfolio-wide report (hundreds of events) is slow: push the
  sum into a SQL `GROUP BY` query first, and only cache totals if that is still too slow.
