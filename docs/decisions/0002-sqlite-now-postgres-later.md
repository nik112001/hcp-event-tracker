# 0002. SQLite now, Postgres when we deploy

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

Session 1 needs a real relational database with zero setup so we can focus on
the data model. A deployed version will have concurrent users and an audit
trail that must not be lost.

## Options considered

1. **SQLite now** - the database is one file, `backend/hcp.db`.
   - Pros: nothing to install; tests use a throwaway file (`conftest.py`); trivially reset with `python -m app.seed`.
   - Cons: one writer at a time; weaker type enforcement (it will store text in a numeric column); some SQL features differ from Postgres.
2. **Postgres now** (local install or Docker).
   - Pros: dev matches production; strict types, real concurrency, native `NUMERIC` and enums.
   - Cons: Docker/setup overhead on day one; slows the learning loop.
3. **Hosted Postgres now** (Supabase, Neon).
   - Pros: no local install, production-like.
   - Cons: network dependency and credentials before we have anything to protect.

## Decision

SQLite for local development and tests; Postgres for any deployment.

## Why

All DB access goes through SQLAlchemy and one `DATABASE_URL` in `db.py`, so the
switch is a config change plus a migration, not a rewrite. The only
SQLite-specific line is `check_same_thread=False`, already guarded.

## Consequences / when we'd revisit

- Migration path: add Alembic (0010), run Postgres in Docker, set
  `DATABASE_URL=postgresql+psycopg://...`, run migrations, run the tests
  against it in CI.
- Switch as soon as we deploy, add concurrent writers, or hit a SQLite vs
  Postgres behaviour difference. A pharma customer would never accept SQLite
  as the system of record for Sunshine Act data.
