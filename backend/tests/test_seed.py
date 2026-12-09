"""Checks that the seed data and the budget math are what we expect."""
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.budget import summarize_budget
from app.db import SessionLocal
from app.main import app
from app.models import Attendee, CostAllocation, CostLine, Event, EventAttendance, Speaker
from app.seed import reset_and_seed


@pytest.fixture()
def session():
    reset_and_seed()  # fresh DB for every test
    with SessionLocal() as s:
        yield s


def test_two_speakers(session):
    assert session.scalar(select(func.count()).select_from(Speaker)) == 2


def test_twenty_five_attendees_all_rsvpd(session):
    assert session.scalar(select(func.count()).select_from(Attendee)) == 25
    assert session.scalar(select(func.count()).select_from(EventAttendance)) == 25


def test_npis_are_synthetic(session):
    npis = session.scalars(select(Attendee.npi)).all() + session.scalars(select(Speaker.npi)).all()
    assert all(len(n) == 10 and n.startswith("9") for n in npis)


def test_budget_summary_math(session):
    event = session.get(Event, 1)
    summary = summarize_budget(event)
    # Dinner 27 x $125 = 3,375; room 1,500; travel 900 + 650; honoraria 3,000 + 2,500
    assert summary.original == Decimal("12000.00")
    assert summary.estimated == Decimal("11925.00")
    assert summary.actual == Decimal("0.00")
    assert summary.remaining == Decimal("75.00")


def test_estimate_becomes_actual_without_double_counting(session):
    event = session.get(Event, 1)
    venue = next(c for c in event.cost_lines if "room" in c.description.lower())
    venue.is_estimate = False          # the real invoice arrived...
    venue.amount = Decimal("1650.00")  # ...and came in $150 higher
    summary = summarize_budget(event)
    assert summary.estimated == Decimal("10425.00")
    assert summary.actual == Decimal("1650.00")
    assert summary.remaining == Decimal("-75.00")  # now over budget


def test_allocations_add_up_to_reportable_lines(session):
    # Every HCP-reportable cost line should be fully attributed to HCPs.
    for line in session.scalars(select(CostLine)).all():
        allocated = sum((a.amount for a in line.allocations), Decimal("0"))
        if line.nature_of_payment.value == "not_reportable":
            assert allocated == 0
        else:
            assert allocated == line.amount, line.description


def test_events_endpoint(session):
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}
    body = client.get("/events/1").json()
    assert body["attendee_count"] == 25
    assert len(body["speakers"]) == 2
    assert body["budget"] == {
        "original": "12000.00", "estimated": "11925.00",
        "actual": "0.00", "remaining": "75.00",
    }
    assert client.get("/events/999").status_code == 404
