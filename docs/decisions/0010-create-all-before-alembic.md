# 0010. `create_all` for now; Alembic migrations from Session 2

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

The schema is brand new and changing daily. `seed.py` currently runs
`drop_all` + `create_all`, wiping and rebuilding the database each time. That
is fine with only synthetic seed data, but it cannot change an existing schema
without losing data.

## Options considered

1. **`Base.metadata.create_all()`** (current).
   - Pros: zero setup; schema always matches models; perfect while iterating.
   - Cons: cannot alter existing tables (add a column, change a type); no history of schema changes; useless once there is data to keep.
2. **Alembic migrations** (versioned scripts, `alembic upgrade head`).
   - Pros: industry standard with SQLAlchemy; every schema change is a reviewed, reversible file in git; same scripts run on SQLite and Postgres.
   - Cons: setup and a new concept to learn; autogenerate needs review; SQLite's limited `ALTER TABLE` needs "batch mode".
3. **Hand-written SQL migration files**.
   - Pros: full control, no tool.
   - Cons: we would be reinventing Alembic, badly.

## Decision

Keep `create_all` for Session 1. **Add Alembic in Session 2**, with an initial
migration generated from the current models.

## Why

Learning the data model was the priority; migrations solve a problem we did not
have yet. They become necessary the moment data must survive a schema change.

## Consequences / when we'd revisit

- After Session 2, all schema changes go through `alembic revision
  --autogenerate` and review; `seed.py` should run migrations, not `create_all`.
- For a pharma customer, a versioned schema history is part of showing the
  system is controlled (the spirit of computer-system validation).
