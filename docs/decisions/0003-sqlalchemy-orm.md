# 0003. SQLAlchemy 2.0 ORM for data access

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

We have ten related tables (events, speakers, cost lines, allocations...) and
will run reporting queries such as "total spend per NPI by nature of payment".
We want readable code, type hints, and portability between SQLite and Postgres.

## Options considered

1. **SQLAlchemy 2.0 ORM** (typed `Mapped[...]` style).
   - Pros: industry standard; relationships (`event.cost_lines`); same code on SQLite and Postgres; drops to SQL expressions when needed; Alembic integrates with it.
   - Cons: a real learning curve (sessions, lazy loading, N+1 queries).
2. **Raw SQL** (`sqlite3` / `psycopg` with hand-written queries).
   - Pros: nothing hidden; you learn SQL deeply; fastest for one-off reports.
   - Cons: manual mapping to objects; SQL-dialect lock-in; easy to introduce injection bugs or drift between schema and code.
3. **SQLModel** (SQLAlchemy + Pydantic in one class).
   - Pros: one class is both table and API schema; less boilerplate with FastAPI.
   - Cons: younger, thinner docs; mixing DB and API shapes couples them (an internal field can leak into responses); lags SQLAlchemy features.

## Decision

SQLAlchemy 2.0 ORM, with separate Pydantic models for API responses.

## Why

It is what most production Python teams use, so it transfers to customer
codebases. Keeping DB models separate from response schemas means we decide
explicitly what leaves the system, which matters when records carry NPIs and
payment data.

## Consequences / when we'd revisit

- Watch for N+1 queries once list endpoints exist (use `selectinload`).
- We may write raw SQL for heavy Open Payments reports; that is fine alongside the ORM.
