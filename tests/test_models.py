from __future__ import annotations

from datetime import date

import pytest

from expense_tracker.exceptions import ValidationError
from expense_tracker.models import Entry, EntryType


def test_entry_normalizes_category_and_description():
    e = Entry(amount=10, category="  food  ", description="  lunch  ")
    assert e.category == "Food"
    assert e.description == "lunch"


def test_entry_defaults_to_today_and_expense():
    e = Entry(amount=5, category="Misc")
    assert e.entry_date == date.today()
    assert e.entry_type is EntryType.EXPENSE


@pytest.mark.parametrize("bad_amount", [0, -5, None])
def test_entry_rejects_non_positive_amount(bad_amount):
    with pytest.raises(ValidationError):
        Entry(amount=bad_amount, category="Food")


def test_entry_rejects_empty_category():
    with pytest.raises(ValidationError):
        Entry(amount=10, category="   ")


def test_signed_amount_negative_for_expense_positive_for_income():
    expense = Entry(amount=20, category="Food", entry_type=EntryType.EXPENSE)
    income = Entry(amount=20, category="Salary", entry_type=EntryType.INCOME)
    assert expense.signed_amount == -20
    assert income.signed_amount == 20


def test_entry_type_accepts_string_value():
    e = Entry(amount=10, category="Food", entry_type="income")
    assert e.entry_type is EntryType.INCOME


def test_to_dict_roundtrip_fields():
    e = Entry(amount=15.5, category="Transport", description="Bus fare",
              entry_date=date(2026, 8, 1), entry_type=EntryType.EXPENSE)
    d = e.to_dict()
    assert d == {
        "id": None,
        "amount": 15.5,
        "category": "Transport",
        "description": "Bus fare",
        "entry_date": "2026-08-01",
        "entry_type": "expense",
    }
