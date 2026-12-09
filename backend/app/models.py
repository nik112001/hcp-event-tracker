"""The data model: one class per table.

Style: SQLAlchemy 2.0 typed mappings. `Mapped[int]` means "this column holds
an int and is required"; `Mapped[str | None]` means it is optional (nullable).

Money is always `Decimal` stored as Numeric(12, 2): exact cents, never floats.
"""
import enum
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base

# One reusable column type for money: up to 10 digits before the point, 2 after.
Money = Numeric(12, 2)


# ---------------------------------------------------------------------------
# Enums: fixed lists of allowed values. Storing them as enums (not free text)
# means the DB rejects typos like "sigend".
# ---------------------------------------------------------------------------

class ContractStatus(str, enum.Enum):
    draft = "draft"                # created, not reviewed
    missing_info = "missing_info"  # e.g. no W-9, no FMV rate, no NPI
    ready = "ready"                # complete, can be sent for signature
    sent = "sent"                  # out for e-signature (DocuSign later)
    signed = "signed"              # fully executed


class CostSource(str, enum.Enum):
    invoice = "invoice"    # a vendor bill (venue, caterer)
    receipt = "receipt"    # proof of a payment already made
    estimate = "estimate"  # a planning number, before the real bill arrives


class NatureOfPayment(str, enum.Enum):
    """Open Payments (Sunshine Act) 'nature of payment' categories.

    A subset of the CMS list: the ones a speaker dinner program produces.
    """
    food_and_beverage = "food_and_beverage"
    travel_and_lodging = "travel_and_lodging"
    compensation_for_services_other_than_consulting = (
        "compensation_for_services_other_than_consulting"  # speaker honoraria
    )
    consulting_fee = "consulting_fee"
    honoraria = "honoraria"
    education = "education"
    gift = "gift"
    # Costs that are real event spend but not reportable to a single HCP
    # (e.g. room rental, AV) until/unless they are allocated.
    not_reportable = "not_reportable"


class FlagSeverity(str, enum.Enum):
    info = "info"
    warning = "warning"
    blocker = "blocker"


class FlagStatus(str, enum.Enum):
    open = "open"          # needs attention
    cleared = "cleared"    # resolved: the issue went away (data fixed)
    approved = "approved"  # issue stands, but a person signed off on it


class ApprovalDecision(str, enum.Enum):
    approved = "approved"
    rejected = "rejected"
    needs_changes = "needs_changes"


# ---------------------------------------------------------------------------
# Core tables
# ---------------------------------------------------------------------------

class Event(Base):
    """One speaker program, e.g. a product-launch dinner."""
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    event_date: Mapped[date] = mapped_column(Date)
    venue_name: Mapped[str] = mapped_column(String(200))
    venue_city: Mapped[str] = mapped_column(String(100))
    venue_state: Mapped[str] = mapped_column(String(2))
    topic: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(30), default="planning")

    # Relationships let us write event.budget, event.cost_lines, etc.
    budget: Mapped["Budget | None"] = relationship(back_populates="event", uselist=False)
    speakers: Mapped[list["Speaker"]] = relationship(back_populates="event")
    attendances: Mapped[list["EventAttendance"]] = relationship(back_populates="event")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="event")
    cost_lines: Mapped[list["CostLine"]] = relationship(back_populates="event")
    flags: Mapped[list["Flag"]] = relationship(back_populates="event")


class Budget(Base):
    """The approved budget for one event (one-to-one with Event).

    Only the *original* amount is stored. Estimated / actual / remaining are
    computed from cost lines, so they can never drift out of sync.
    """
    __tablename__ = "budgets"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), unique=True)
    original_amount: Mapped[Decimal] = mapped_column(Money)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    event: Mapped[Event] = relationship(back_populates="budget")


class Speaker(Base):
    """An HCP contracted to present at the event.

    Kept separate from Attendee because speakers carry contracting and
    compliance data (FMV rate, caps, training) that audience members do not.
    """
    __tablename__ = "speakers"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    credentials: Mapped[str] = mapped_column(String(50))  # e.g. "MD"
    specialty: Mapped[str] = mapped_column(String(100))
    npi: Mapped[str] = mapped_column(String(10))  # National Provider Identifier
    tier: Mapped[int] = mapped_column()  # 1 = national KOL ... 3 = local
    fmv_rate: Mapped[Decimal] = mapped_column(Money)  # fair-market-value honorarium
    # Comma-separated for v1 simplicity, e.g. "launch-product-moa,dosing".
    trained_topics: Mapped[str] = mapped_column(Text, default="")
    annual_cap: Mapped[Decimal] = mapped_column(Money)  # max $ per year to this HCP
    selection_reason: Mapped[str] = mapped_column(Text, default="")
    compliance_approved: Mapped[bool] = mapped_column(default=False)

    event: Mapped[Event] = relationship(back_populates="speakers")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="speaker")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}, {self.credentials}"


class Attendee(Base):
    """An HCP who can attend events. One row per person, ever.

    NPI is unique: the same doctor at two events is the same Attendee row,
    with two EventAttendance rows.
    """
    __tablename__ = "attendees"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    credentials: Mapped[str] = mapped_column(String(50))
    specialty: Mapped[str] = mapped_column(String(100))
    npi: Mapped[str] = mapped_column(String(10), unique=True)
    state: Mapped[str] = mapped_column(String(2))  # licensure state; some states ban meals

    attendances: Mapped[list["EventAttendance"]] = relationship(back_populates="attendee")
    allocations: Mapped[list["CostAllocation"]] = relationship(back_populates="attendee")


class EventAttendance(Base):
    """Join table: which attendee came to which event, when, on what topic.

    Having one row per (attendee, event) is what makes the repeat-attendee
    rule a simple query: "same NPI + same topic, more than once in 12 months".
    """
    __tablename__ = "event_attendances"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    attendee_id: Mapped[int] = mapped_column(ForeignKey("attendees.id"))
    topic: Mapped[str] = mapped_column(String(200))  # copied from event at sign-in
    signed_in_at: Mapped[datetime | None] = mapped_column(DateTime)  # None = RSVP'd, no-show

    event: Mapped[Event] = relationship(back_populates="attendances")
    attendee: Mapped[Attendee] = relationship(back_populates="attendances")


class Contract(Base):
    """A speaker agreement for one event."""
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    speaker_id: Mapped[int] = mapped_column(ForeignKey("speakers.id"))
    status: Mapped[ContractStatus] = mapped_column(Enum(ContractStatus), default=ContractStatus.draft)
    honorarium_amount: Mapped[Decimal] = mapped_column(Money)
    missing_items: Mapped[str] = mapped_column(Text, default="")  # e.g. "W-9"
    docusign_envelope_id: Mapped[str | None] = mapped_column(String(100))  # filled in later
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    signed_at: Mapped[datetime | None] = mapped_column(DateTime)

    event: Mapped[Event] = relationship(back_populates="contracts")
    speaker: Mapped[Speaker] = relationship(back_populates="contracts")


class CostLine(Base):
    """One line of spend: an estimate, an invoice line, or a receipt.

    The `amount` is the total for the line (e.g. the whole dinner bill).
    Who that money is attributed to lives in CostAllocation.
    """
    __tablename__ = "cost_lines"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    description: Mapped[str] = mapped_column(String(300))
    vendor: Mapped[str | None] = mapped_column(String(200))
    source: Mapped[CostSource] = mapped_column(Enum(CostSource))
    nature_of_payment: Mapped[NatureOfPayment] = mapped_column(Enum(NatureOfPayment))
    amount: Mapped[Decimal] = mapped_column(Money)
    is_estimate: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    event: Mapped[Event] = relationship(back_populates="cost_lines")
    allocations: Mapped[list["CostAllocation"]] = relationship(back_populates="cost_line")


class CostAllocation(Base):
    """How much of one CostLine is attributed to one HCP.

    Open Payments is reported per HCP (by NPI), not per receipt. A $1,500
    dinner for 25 doctors becomes 25 allocation rows of $60 each. A speaker's
    travel is one allocation of 100% to that speaker.

    Exactly one of attendee_id / speaker_id should be set.
    """
    __tablename__ = "cost_allocations"

    id: Mapped[int] = mapped_column(primary_key=True)
    cost_line_id: Mapped[int] = mapped_column(ForeignKey("cost_lines.id"))
    attendee_id: Mapped[int | None] = mapped_column(ForeignKey("attendees.id"))
    speaker_id: Mapped[int | None] = mapped_column(ForeignKey("speakers.id"))
    amount: Mapped[Decimal] = mapped_column(Money)

    cost_line: Mapped[CostLine] = relationship(back_populates="allocations")
    attendee: Mapped[Attendee | None] = relationship(back_populates="allocations")
    speaker: Mapped[Speaker | None] = relationship()


class Flag(Base):
    """A compliance or budget issue a rule found, e.g. 'repeat attendee'."""
    __tablename__ = "flags"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    rule: Mapped[str] = mapped_column(String(100))  # machine name, e.g. "repeat_attendee"
    severity: Mapped[FlagSeverity] = mapped_column(Enum(FlagSeverity))
    status: Mapped[FlagStatus] = mapped_column(Enum(FlagStatus), default=FlagStatus.open)
    message: Mapped[str] = mapped_column(Text)  # human explanation
    note: Mapped[str] = mapped_column(Text, default="")  # reviewer's note when clearing/approving
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    event: Mapped[Event] = relationship(back_populates="flags")


class Approval(Base):
    """An audit-trail entry: who decided what, about which record, and when.

    "Polymorphic" via target_type + target_id: one table can record approvals
    of a Contract, a Flag, a Budget, etc. without a column for each.
    Example: target_type="flag", target_id=7.
    """
    __tablename__ = "approvals"

    id: Mapped[int] = mapped_column(primary_key=True)
    target_type: Mapped[str] = mapped_column(String(50))
    target_id: Mapped[int] = mapped_column()
    approver_name: Mapped[str] = mapped_column(String(100))
    approver_role: Mapped[str] = mapped_column(String(100))  # e.g. "Compliance"
    decision: Mapped[ApprovalDecision] = mapped_column(Enum(ApprovalDecision))
    note: Mapped[str] = mapped_column(Text, default="")
    decided_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
