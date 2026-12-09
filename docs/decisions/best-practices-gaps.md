# Best-practice gaps in the Session 1 code

An honest review of `backend/` as of the end of Session 1. Session 1
deliberately focused on the data model, so most of these are expected. None
are implemented yet; this is the backlog, in priority order.

Effort: **S** = under an hour, **M** = a few hours, **L** = a session or more.

## Priority 1: do in Session 2

| # | Gap | What it is | Why it matters | Effort | When |
|---|---|---|---|---|---|
| 1 | **Database migrations (Alembic)** | Versioned, reviewable schema-change scripts instead of `drop_all`/`create_all`. | Today any schema change wipes the DB. Required before Postgres or any data worth keeping. See ADR 0010. | M | S2 |
| 2 | **CI with GitHub Actions** | A workflow that runs lint + `pytest` on every push and PR. | Proves tests pass on a clean machine, not just yours; a green check on every PR is the first thing a reviewer looks for. | S | S2 |
| 3 | **Lint + format with ruff** | One fast tool for linting (unused imports, bugs) and formatting (consistent style). Config in a `pyproject.toml`. | Removes style debates, catches real bugs, and is the current Python standard. | S | S2 |
| 4 | **Missing DB constraints** | `CheckConstraint` that exactly one of `attendee_id`/`speaker_id` is set on `CostAllocation`; unique (`event_id`, `attendee_id`) on `EventAttendance`; `Event.status` as an enum; non-negative money checks. | Rules that live only in comments get broken. For Sunshine Act data, the DB should refuse impossible rows. See ADRs 0006-0008. | S | S2 (with first migration) |
| 5 | **Config via pydantic-settings** | A typed `Settings` class that reads `.env` and validates it, replacing `os.getenv` in `db.py`. | One place lists every setting with types and defaults; the app fails fast at startup on a bad value instead of mid-request. Also makes tests easier to configure than setting env vars before import (`conftest.py`). | S | S2 |

## Priority 2: before the feature set grows (Sessions 2-3)

| # | Gap | What it is | Why it matters | Effort | When |
|---|---|---|---|---|---|
| 6 | **Separate API / service / data layers** | Routes only handle HTTP; business rules (flag checks, allocation splits) live in `services/`; queries in a repository or query module. | `main.py` currently builds the response by hand from ORM objects. Once flag rules and contract workflows arrive, mixing them into routes makes them hard to test and reuse. | M | S3 (as flag rules land) |
| 7 | **Input validation on write endpoints** | Pydantic request models with constraints (e.g. `Decimal` with `ge=0, decimal_places=2`, NPI = 10 digits, state = 2 letters) plus service-level checks (allocations sum to line amount; approval target exists). | No write endpoints exist yet, so this is about doing it right from the first POST. Bad input is the main source of bad compliance data. | M | With first POST/PATCH |
| 8 | **Response schemas: finish the job** | `GET /events/{id}` already uses Pydantic `response_model`s (good), but maps fields by hand. Use `model_config = ConfigDict(from_attributes=True)`, give `/health` a model, and use `Annotated[Session, Depends(get_session)]` (FastAPI's current recommended style). | Less hand-written mapping, consistent output across endpoints, and never returning raw ORM objects or dicts that could leak fields. | S | S2-S3 |
| 9 | **Type checking (mypy or pyright)** | Run a static type checker over `app/` in CI. | We already write type hints; nothing checks them. SQLAlchemy 2.0's `Mapped[...]` style is designed for this. | S | S3 |
| 10 | **Pre-commit hooks** | Run ruff (and later the type checker) automatically before each commit. | Catches problems before they reach CI; keeps commits clean. | S | S3, after ruff |
| 11 | **Transaction handling in `get_session`** | Commit on success and roll back on error per request, rather than leaving it to each route. | Not an issue for read-only endpoints; becomes one with the first write. A half-saved approval is an audit problem. | S | With first write endpoint |

## Priority 3: before any deployment

| # | Gap | What it is | Why it matters | Effort | When |
|---|---|---|---|---|---|
| 12 | **Structured logging** | Python `logging` (JSON format later) with request IDs instead of `print`. Never log PII such as names or NPIs in full. | Debugging a deployed app without logs is guesswork; a compliance customer will ask what is logged. | S | S4 |
| 13 | **Timezone-aware timestamps** | `DateTime(timezone=True)` and UTC everywhere; `server_default=func.now()` is naive today. | Audit trails need unambiguous times ("approved at 5pm" in which zone?). | S | With Alembic (S2-S3) |
| 14 | **Audit trail integrity** | Approvals append-only (no update/delete), validated `target_type`, real user identity instead of free-text `approver_name`. | See ADR 0009. Auditors expect the log to be tamper-evident. | M | With auth (S4+) |
| 15 | **Authentication and roles** | Who is calling the API and what they may do (planner vs compliance vs finance). | Needed before any non-local use; approvals mean nothing without identity. | L | S4+ |
| 16 | **Dependency hygiene** | Move to `pyproject.toml`; a lock file (e.g. `uv lock` or `pip-tools`) separating runtime from dev deps; replace the deprecated `httpx` test-client dependency the test run warns about. | Reproducible installs; no test tools in production images. | S | S2-S3 |
| 17 | **Test coverage and structure** | Coverage report (`pytest-cov`), split tests by module, add tests for edge cases (rounding on uneven splits, missing budget). | Seven tests is a good start; coverage tells us what is untested. | S | Ongoing |
| 18 | **Speaker as a per-event row** | `Speaker` has `event_id`, so the same HCP is duplicated across events. | Annual-cap checks need one speaker across events; mirrors how `Attendee` already works. See ADR 0007. | M | When cap rules land |

## What Session 1 already does well

- Money is `Decimal` everywhere, with a test that proves the math.
- Secrets live in `.env` (git-ignored) with a placeholder `.env.example`.
- Typed SQLAlchemy 2.0 models and type hints on functions.
- Tests run against a throwaway database, never the dev DB.
- All data is synthetic, with fake NPIs that cannot collide with real ones.
