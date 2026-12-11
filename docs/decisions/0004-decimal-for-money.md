# 0004. Decimal / Numeric(12, 2) for money

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

Every number that matters here is money: budgets, FMV honoraria, meal
allocations, and per-HCP totals that get reported to CMS under the Sunshine Act.
A one-cent discrepancy between our totals and the vendor invoice is an audit
finding.

## Options considered

1. **`Decimal` in Python, `Numeric(12, 2)` in the DB** (`Money` in `models.py`).
   - Pros: exact base-10 arithmetic; `Decimal("0.10") * 3 == Decimal("0.30")`; JSON serialises as `"75.00"`, matching how finance reads it.
   - Cons: must remember to build from strings, not floats; slightly slower; SQLite stores it loosely (Postgres enforces it).
2. **`float`**.
   - Pros: simplest, fastest, native JSON number.
   - Cons: binary floating point cannot represent 0.10 exactly; sums drift by fractions of a cent. Unacceptable for reported spend.
3. **Integer cents** (`amount_cents: int`).
   - Pros: exact; fast; what Stripe and many payment systems use.
   - Cons: every display and input needs converting; easy to mix up dollars and cents; division (splitting a dinner 27 ways) still needs a rounding rule.

## Decision

`Decimal` with `Numeric(12, 2)` for every money column.

## Why

Exact, readable, and the values in code, DB and API all look like the dollar
amounts a compliance reviewer sees on an invoice. Integer cents was a close
second; we chose readability for a learning project.

## Consequences / when we'd revisit

- We still need an explicit rounding rule (e.g. `ROUND_HALF_UP`, remainder to
  one allocation) when splits do not divide evenly. Add with the allocation logic.
- Revisit for integer cents only if we integrate deeply with a cents-based payments API.
