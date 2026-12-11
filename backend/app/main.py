"""The web API. Run from backend/:   uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs for auto-generated interactive docs.
"""
from datetime import date
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .budget import summarize_budget
from .db import get_session
from .models import Event

app = FastAPI(title="HCP Event Tracker", version="0.1.0")


# --- Response shapes ------------------------------------------------------
# Pydantic models describe exactly what JSON we send back. FastAPI uses them
# to validate output and to build the /docs page.

class BudgetSummaryOut(BaseModel):
    original: Decimal
    estimated: Decimal
    actual: Decimal
    remaining: Decimal


class SpeakerOut(BaseModel):
    id: int
    name: str
    npi: str
    tier: int
    fmv_rate: Decimal
    compliance_approved: bool


class EventOut(BaseModel):
    id: int
    name: str
    event_date: date
    venue: str
    topic: str
    status: str
    speakers: list[SpeakerOut]
    attendee_count: int
    budget: BudgetSummaryOut


# --- Routes ---------------------------------------------------------------

@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check: 'is the server up?'"""
    return {"status": "ok"}


@app.get("/events/{event_id}", response_model=EventOut)
def get_event(event_id: int, session: Session = Depends(get_session)) -> EventOut:
    """One event with its speakers, headcount and budget summary."""
    event = session.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    summary = summarize_budget(event)
    return EventOut(
        id=event.id,
        name=event.name,
        event_date=event.event_date,
        venue=f"{event.venue_name}, {event.venue_city}, {event.venue_state}",
        topic=event.topic,
        status=event.status,
        speakers=[
            SpeakerOut(id=s.id, name=s.full_name, npi=s.npi, tier=s.tier,
                       fmv_rate=s.fmv_rate, compliance_approved=s.compliance_approved)
            for s in event.speakers
        ],
        attendee_count=len(event.attendances),
        budget=BudgetSummaryOut(**summary.__dict__),
    )
