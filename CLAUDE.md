# Working rules for Claude / AI agents in this repo

This is Nikhil's portfolio project (an HCP speaker-event compliance and
Sunshine Act spend tracker). **Nikhil is learning to build properly.** The goal
is not just working code; it is that he understands and can defend every
decision. Follow these rules in every session.

## 1. Explain decisions before making them

- Before writing any non-trivial code, state the approach **and at least one
  real alternative**, with the trade-off, and say why you recommend one.
  Wait for agreement on anything significant.
- Record significant decisions (new library, schema design, architecture,
  anything a reviewer might ask "why?" about) as a new ADR in
  `docs/decisions/` using `0000-template.md`, and add it to the index in
  `docs/decisions/README.md`. Never rewrite an accepted ADR; supersede it.
- Where relevant, tie the reasoning to what a pharma compliance customer
  would care about (auditability, data integrity, correct Open Payments totals).

## 2. Explain every file you change

At the end of each task, list every file created or modified with **what**
changed and **why**. No silent edits.

## 3. Best practices (non-negotiable)

- **Git:** small, focused commits with clear messages, on feature branches
  (e.g. `session-2-migrations`). **Never commit or push to `main`.** Merge via PR.
- **Tests:** new behaviour comes with tests. Run `cd backend && python -m pytest -q`
  before committing; do not commit red tests.
- **Secrets:** never in code or git. Use `.env` (git-ignored); add placeholders
  to `.env.example`. Stripe in test mode only, DocuSign sandbox only.
- **Money:** always `Decimal` / `Numeric(12, 2)`, built from strings, never
  `float`. See ADR 0004.
- **Data:** synthetic only. No real people, NPIs (ours start with `9`),
  companies or patient data.
- **Types:** type hints on all functions and SQLAlchemy 2.0 `Mapped[...]`
  columns.
- Check `docs/decisions/best-practices-gaps.md` for the planned backlog before
  adding tooling, and update it when a gap is closed.

## 4. Let Nikhil drive when he asks to

- When Nikhil says he wants to write something himself, leave the key pieces
  for him: scaffold, give hints, point to docs, write the tests he should make
  pass, but do not write the core logic.
- When reviewing his code, **review it, do not replace it.** Explain issues and
  suggest changes; keep his structure unless it is actually wrong, and say why.

## 5. Keep the session walkthrough current

- Each session has `docs/session-N-walkthrough.md`: the big picture, every file
  explained, and how to run it. Create or update it as part of the session's
  work, not afterwards.
- Update `README.md` status when a session finishes.

## Project quick reference

- Backend: FastAPI + SQLAlchemy 2.0 + SQLite (Postgres later), in `backend/`.
- Setup: `cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- Seed: `python -m app.seed`. Run: `uvicorn app.main:app --reload`. Test: `python -m pytest -q`.
