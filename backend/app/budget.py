"""Budget-vs-actual math, kept in one small function so the API and the
tests use exactly the same rules.

Convention (v1): a CostLine starts life as an estimate. When the real
invoice/receipt arrives, that SAME line is updated (is_estimate=False, new
amount, source=invoice). So a dollar is never counted as both estimated and
actual, and:

    remaining = original - estimated - actual
"""
from dataclasses import dataclass
from decimal import Decimal

from .models import Event

ZERO = Decimal("0.00")


@dataclass
class BudgetSummary:
    original: Decimal   # what was approved
    estimated: Decimal  # lines still waiting for a real bill
    actual: Decimal     # lines backed by an invoice or receipt
    remaining: Decimal  # original - estimated - actual (negative = over budget)


def summarize_budget(event: Event) -> BudgetSummary:
    original = event.budget.original_amount if event.budget else ZERO
    estimated = sum((c.amount for c in event.cost_lines if c.is_estimate), ZERO)
    actual = sum((c.amount for c in event.cost_lines if not c.is_estimate), ZERO)
    return BudgetSummary(
        original=original,
        estimated=estimated,
        actual=actual,
        remaining=original - estimated - actual,
    )
