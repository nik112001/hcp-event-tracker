# hcp-event-tracker

A compliance and spend tracker for pharma HCP (healthcare professional) speaker
events: speaker selection and contracting, attendee sign-in, cost capture,
budget vs. actual, and Sunshine Act / Open Payments per-HCP spend reporting.

**All data is synthetic.** No real people, NPIs, or companies.

## Status

**Session 1: data model + backend skeleton.** FastAPI + SQLAlchemy 2.0 + SQLite,
with one seeded demo event (2 speakers, 25 attendees, estimated costs allocated
per HCP) and two endpoints: `GET /health` and `GET /events/{id}`.

For a file-by-file explanation, see [docs/session-1-walkthrough.md](docs/session-1-walkthrough.md).

## Run locally

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed               # creates hcp.db with the demo event
uvicorn app.main:app --reload    # http://127.0.0.1:8000/docs
python -m pytest -q              # run the tests
```

Copy `.env.example` to `.env` for configuration. Never commit `.env`.
