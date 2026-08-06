"""Aggregation helpers for summarizing entries."""

from __future__ import annotations

from dataclasses import dataclass

from expense_tracker.models import Entry, EntryType


@dataclass(slots=True)
class MonthSummary:
    """Totals for a set of entries (typically one month)."""

    total_expense: float
    total_income: float

    @property
    def balance(self) -> float:
        return self.total_income - self.total_expense


@dataclass(slots=True)
class CategoryShare:
    """A category's total spend and its share of overall spending."""

    category: str
    amount: float
    percent: float


def summarize(entries: list[Entry]) -> MonthSummary:
    """Compute total expense, total income, and balance for a list of entries."""
    total_expense = sum(e.amount for e in entries if e.entry_type is EntryType.EXPENSE)
    total_income = sum(e.amount for e in entries if e.entry_type is EntryType.INCOME)
    return MonthSummary(total_expense=total_expense, total_income=total_income)


def category_breakdown(entries: list[Entry]) -> list[CategoryShare]:
    """Break down expense entries by category, sorted by amount descending.

    Income entries are ignored — this answers "where did the money go?".
    """
    totals: dict[str, float] = {}
    for entry in entries:
        if entry.entry_type is not EntryType.EXPENSE:
            continue
        totals[entry.category] = totals.get(entry.category, 0.0) + entry.amount

    grand_total = sum(totals.values())
    shares = [
        CategoryShare(
            category=category,
            amount=amount,
            percent=(amount / grand_total * 100) if grand_total else 0.0,
        )
        for category, amount in totals.items()
    ]
    return sorted(shares, key=lambda s: s.amount, reverse=True)
