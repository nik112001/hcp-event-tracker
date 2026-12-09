"""Create the tables and load ONE synthetic event.

Run from the backend/ folder:   python -m app.seed

Idempotent: it drops every table and recreates it, so running it twice gives
the same result. ALL people, NPIs and businesses here are made up.

Synthetic NPI convention: real NPIs are 10 digits starting with 1 or 2.
Ours start with 9, so they can never collide with a real provider.
"""
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from .db import Base, SessionLocal, engine
from .models import (
    Attendee,
    Budget,
    Contract,
    ContractStatus,
    CostAllocation,
    CostLine,
    CostSource,
    Event,
    EventAttendance,
    NatureOfPayment,
    Speaker,
)

EVENT_TOPIC = "Launch product: mechanism of action and dosing"
MEAL_PER_PERSON = Decimal("125.00")

# 25 made-up HCPs: (first, last, credentials, specialty, state)
FAKE_HCPS = [
    ("Avery", "Calder", "MD", "Cardiology", "NJ"),
    ("Brooke", "Danvers", "DO", "Internal Medicine", "NJ"),
    ("Caleb", "Okafor", "MD", "Cardiology", "NJ"),
    ("Dana", "Whitfield", "NP", "Cardiology", "NJ"),
    ("Elliot", "Marsh", "MD", "Family Medicine", "PA"),
    ("Farah", "Siddiq", "MD", "Internal Medicine", "NJ"),
    ("Grant", "Holloway", "PA", "Cardiology", "NJ"),
    ("Hana", "Kobayashi", "MD", "Endocrinology", "NY"),
    ("Isaac", "Brennan", "MD", "Cardiology", "NJ"),
    ("Jada", "Ellison", "DO", "Family Medicine", "NJ"),
    ("Kiran", "Mehta", "MD", "Cardiology", "NJ"),
    ("Lena", "Vasquez", "MD", "Internal Medicine", "PA"),
    ("Marcus", "Thorne", "MD", "Nephrology", "NJ"),
    ("Nadia", "Petrov", "NP", "Internal Medicine", "NJ"),
    ("Owen", "Fairbanks", "MD", "Cardiology", "NY"),
    ("Priya", "Raman", "MD", "Endocrinology", "NJ"),
    ("Quinn", "Larkin", "PA", "Family Medicine", "NJ"),
    ("Rosa", "Delgado", "MD", "Cardiology", "NJ"),
    ("Samuel", "Achebe", "MD", "Internal Medicine", "NJ"),
    ("Tessa", "Lindqvist", "DO", "Cardiology", "PA"),
    ("Umar", "Haddad", "MD", "Nephrology", "NJ"),
    ("Vera", "Castellano", "MD", "Family Medicine", "NJ"),
    ("Wes", "Okonkwo", "MD", "Cardiology", "NJ"),
    ("Ximena", "Duarte", "NP", "Cardiology", "NY"),
    ("Yusuf", "Karim", "MD", "Internal Medicine", "NJ"),
]


def fake_npi(n: int) -> str:
    """Synthetic 10-digit NPI: '9' prefix marks it as fake."""
    return f"9{n:09d}"


def seed(session: Session) -> Event:
    # 1. The event and its approved budget ---------------------------------
    event = Event(
        name="Product-launch dinner program",
        event_date=date(2027, 1, 21),
        venue_name="The Copper Lantern (synthetic venue)",
        venue_city="Princeton",
        venue_state="NJ",
        topic=EVENT_TOPIC,
        status="planning",
    )
    event.budget = Budget(original_amount=Decimal("12000.00"))
    session.add(event)

    # 2. Two speakers ------------------------------------------------------
    s1 = Speaker(
        event=event, first_name="Miriam", last_name="Ashford", credentials="MD",
        specialty="Cardiology", npi=fake_npi(900_001), tier=1,
        fmv_rate=Decimal("3000.00"), annual_cap=Decimal("50000.00"),
        trained_topics="launch-product-moa,launch-product-dosing",
        selection_reason="National KOL; trained on launch deck; strong regional reach.",
        compliance_approved=True,
    )
    s2 = Speaker(
        event=event, first_name="Theo", last_name="Brandt", credentials="MD",
        specialty="Internal Medicine", npi=fake_npi(900_002), tier=2,
        fmv_rate=Decimal("2500.00"), annual_cap=Decimal("35000.00"),
        trained_topics="launch-product-moa",
        selection_reason="Regional speaker; local practice in NJ; prior program feedback strong.",
        compliance_approved=False,  # still pending: something for a later flag rule
    )
    session.add_all([s1, s2])

    # Contracts: one ready to send, one waiting on paperwork.
    session.add_all([
        Contract(event=event, speaker=s1, status=ContractStatus.ready,
                 honorarium_amount=s1.fmv_rate),
        Contract(event=event, speaker=s2, status=ContractStatus.missing_info,
                 honorarium_amount=s2.fmv_rate, missing_items="W-9"),
    ])

    # 3. 25 attendees + their RSVP (attendance) rows -----------------------
    attendees = []
    for i, (first, last, cred, spec, state) in enumerate(FAKE_HCPS, start=1):
        a = Attendee(first_name=first, last_name=last, credentials=cred,
                     specialty=spec, npi=fake_npi(i), state=state)
        attendees.append(a)
        # signed_in_at stays None until the night of the event.
        session.add(EventAttendance(event=event, attendee=a, topic=EVENT_TOPIC))
    session.add_all(attendees)

    # 4. Estimated cost lines + per-HCP allocations ------------------------
    headcount = len(attendees) + 2  # attendees + both speakers eat dinner
    meal = CostLine(
        event=event, description=f"Dinner, {headcount} guests @ ${MEAL_PER_PERSON}/person",
        vendor="The Copper Lantern (synthetic venue)", source=CostSource.estimate,
        nature_of_payment=NatureOfPayment.food_and_beverage,
        amount=MEAL_PER_PERSON * headcount, is_estimate=True,
    )
    # Each HCP who eats gets their share attributed to their NPI.
    for a in attendees:
        meal.allocations.append(CostAllocation(attendee=a, amount=MEAL_PER_PERSON))
    for s in (s1, s2):
        meal.allocations.append(CostAllocation(speaker=s, amount=MEAL_PER_PERSON))

    venue = CostLine(
        event=event, description="Private room rental + AV",
        vendor="The Copper Lantern (synthetic venue)", source=CostSource.estimate,
        nature_of_payment=NatureOfPayment.not_reportable,  # not a transfer to an HCP
        amount=Decimal("1500.00"), is_estimate=True,
    )

    lines = [meal, venue]
    travel_estimates = {s1: Decimal("900.00"), s2: Decimal("650.00")}
    for s, cost in travel_estimates.items():
        travel = CostLine(
            event=event, description=f"Travel + 1 night hotel: {s.full_name}",
            vendor=None, source=CostSource.estimate,
            nature_of_payment=NatureOfPayment.travel_and_lodging,
            amount=cost, is_estimate=True,
        )
        travel.allocations.append(CostAllocation(speaker=s, amount=cost))
        honorarium = CostLine(
            event=event, description=f"Speaker honorarium (FMV): {s.full_name}",
            vendor=None, source=CostSource.estimate,
            nature_of_payment=NatureOfPayment.compensation_for_services_other_than_consulting,
            amount=s.fmv_rate, is_estimate=True,
        )
        honorarium.allocations.append(CostAllocation(speaker=s, amount=s.fmv_rate))
        lines += [travel, honorarium]
    session.add_all(lines)

    session.commit()
    return event


def reset_and_seed() -> Event:
    """Drop everything, recreate the schema, load the demo event."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        return seed(session)


if __name__ == "__main__":
    ev = reset_and_seed()
    print(f"Seeded event {ev.id}: {ev.name} on {ev.event_date}")
