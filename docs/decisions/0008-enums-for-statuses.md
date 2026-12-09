# 0008. Enums for statuses and categories

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

Many columns have a fixed set of valid values: contract status, cost source,
Open Payments nature of payment, flag severity and status, approval decision.
Workflow rules and reports branch on these values.

## Options considered

1. **Python `str, Enum` classes mapped with SQLAlchemy `Enum(...)`**.
   - Pros: typos fail loudly (`ContractStatus.sigend` is an error); editor autocomplete; FastAPI shows allowed values in `/docs`; stored as readable strings.
   - Cons: adding a value needs a code change and, on Postgres, a migration; SQLite only enforces it in Python, not in the file.
2. **Free-text strings**.
   - Pros: maximum flexibility; no migrations to add a status.
   - Cons: "Signed", "signed" and "sigend" all get stored; reports silently miss rows.
3. **Lookup table** (e.g. `contract_statuses` with a foreign key).
   - Pros: values editable by admins without a deploy; can carry labels and sort order.
   - Cons: extra joins and seed data; overkill until customers need to customise lists.

## Decision

Python enums for every fixed list.

## Why

Nature of payment must match CMS's category list exactly or the Open Payments
submission is rejected; an enum makes invalid categories impossible to save.

## Consequences / when we'd revisit

- Gap: `Event.status` is still a free-text `String(30)` defaulting to
  `"planning"`. It should become an `EventStatus` enum (Session 2).
- Revisit with a lookup table if customers need their own categories or
  statuses per company.
