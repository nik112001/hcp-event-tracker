# Architecture Decision Records (ADRs)

An ADR is a short note that records one significant decision: the context, the
real alternatives we weighed, what we chose, why, and when we would change our
mind. The point is that six months from now (or in an interview) we can answer
"why did you do it this way?" without guessing.

## How to add one

1. Copy `0000-template.md` to `NNNN-short-title.md` using the next number.
2. Fill it in (aim for 150-250 words, at least two real alternatives).
3. Add a row to the index below in the same commit as the code it describes.
4. Never rewrite an accepted decision. If we change our mind, write a new ADR
   and mark the old one "Superseded by NNNN".

## Index

| # | Decision | Status | Session |
|---|---|---|---|
| [0001](0001-fastapi-web-framework.md) | FastAPI over Flask and Django | Accepted | 1 |
| [0002](0002-sqlite-now-postgres-later.md) | SQLite for dev/tests now, Postgres on deploy | Accepted | 1 |
| [0003](0003-sqlalchemy-orm.md) | SQLAlchemy 2.0 ORM over raw SQL and SQLModel | Accepted | 1 |
| [0004](0004-decimal-for-money.md) | `Decimal` / `Numeric(12,2)` for money, not float or integer cents | Accepted | 1 |
| [0005](0005-computed-budget-totals.md) | Compute budget totals from cost lines, store only the approved amount | Accepted | 1 |
| [0006](0006-cost-allocation-table.md) | Separate `CostAllocation` table for per-HCP splits, not JSON | Accepted | 1 |
| [0007](0007-event-attendance-join-table.md) | `EventAttendance` join table, not an attendee list on Event | Accepted | 1 |
| [0008](0008-enums-for-statuses.md) | Enums for statuses and categories, not free text | Accepted | 1 |
| [0009](0009-polymorphic-approval.md) | One polymorphic `Approval` table (accepting no FK integrity for now) | Accepted | 1 |
| [0010](0010-create-all-before-alembic.md) | `create_all` in Session 1, Alembic migrations from Session 2 | Accepted | 1 |

See also [best-practices-gaps.md](best-practices-gaps.md): known gaps in the
Session 1 code and when we plan to close them.
