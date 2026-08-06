from __future__ import annotations

from expense_tracker.models import Entry, EntryType
from expense_tracker.reports import category_breakdown, summarize


def _entries():
    return [
        Entry(amount=100, category="Food", entry_type=EntryType.EXPENSE),
        Entry(amount=50, category="Food", entry_type=EntryType.EXPENSE),
        Entry(amount=200, category="Rent", entry_type=EntryType.EXPENSE),
        Entry(amount=1000, category="Salary", entry_type=EntryType.INCOME),
    ]


def test_summarize_totals_and_balance():
    summary = summarize(_entries())
    assert summary.total_expense == 350
    assert summary.total_income == 1000
    assert summary.balance == 650


def test_summarize_empty_list():
    summary = summarize([])
    assert summary.total_expense == 0
    assert summary.total_income == 0
    assert summary.balance == 0


def test_category_breakdown_sorted_and_ignores_income():
    breakdown = category_breakdown(_entries())
    categories = [share.category for share in breakdown]
    assert categories == ["Rent", "Food"]  # Rent (200) before Food (150)
    assert "Salary" not in categories


def test_category_breakdown_percentages_sum_to_100():
    breakdown = category_breakdown(_entries())
    total_percent = sum(share.percent for share in breakdown)
    assert round(total_percent, 6) == 100.0


def test_category_breakdown_empty_when_no_expenses():
    income_only = [Entry(amount=500, category="Salary", entry_type=EntryType.INCOME)]
    assert category_breakdown(income_only) == []
