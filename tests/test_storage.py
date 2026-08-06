from __future__ import annotations

from datetime import date

import pytest

from expense_tracker.exceptions import EntryNotFoundError
from expense_tracker.models import Entry, EntryType


def test_add_assigns_id(repo):
    entry = repo.add(Entry(amount=100, category="Food"))
    assert entry.id is not None


def test_get_returns_saved_entry(repo):
    saved = repo.add(Entry(amount=50, category="Transport", description="Taxi"))
    fetched = repo.get(saved.id)
    assert fetched.amount == 50
    assert fetched.category == "Transport"
    assert fetched.description == "Taxi"


def test_get_missing_raises(repo):
    with pytest.raises(EntryNotFoundError):
        repo.get(999)


def test_update_persists_changes(repo):
    entry = repo.add(Entry(amount=10, category="Food"))
    entry.amount = 25
    entry.category = "Groceries"
    repo.update(entry)
    fetched = repo.get(entry.id)
    assert fetched.amount == 25
    assert fetched.category == "Groceries"


def test_update_missing_raises(repo):
    ghost = Entry(amount=10, category="Food")
    ghost.id = 12345
    with pytest.raises(EntryNotFoundError):
        repo.update(ghost)


def test_delete_removes_entry(repo):
    entry = repo.add(Entry(amount=10, category="Food"))
    repo.delete(entry.id)
    with pytest.raises(EntryNotFoundError):
        repo.get(entry.id)


def test_delete_missing_raises(repo):
    with pytest.raises(EntryNotFoundError):
        repo.delete(999)


def test_list_entries_filters_by_month(repo):
    repo.add(Entry(amount=10, category="Food", entry_date=date(2026, 8, 5)))
    repo.add(Entry(amount=20, category="Food", entry_date=date(2026, 7, 5)))
    august = repo.list_entries(month="2026-08")
    assert len(august) == 1
    assert august[0].amount == 10


def test_list_entries_filters_by_category_case_insensitive(repo):
    repo.add(Entry(amount=10, category="Food"))
    repo.add(Entry(amount=20, category="Transport"))
    results = repo.list_entries(category="food")
    assert len(results) == 1
    assert results[0].category == "Food"


def test_list_entries_filters_by_type(repo):
    repo.add(Entry(amount=10, category="Food", entry_type=EntryType.EXPENSE))
    repo.add(Entry(amount=1000, category="Salary", entry_type=EntryType.INCOME))
    incomes = repo.list_entries(entry_type=EntryType.INCOME)
    assert len(incomes) == 1
    assert incomes[0].category == "Salary"


def test_list_entries_filters_by_search(repo):
    repo.add(Entry(amount=10, category="Food", description="Lunch with team"))
    repo.add(Entry(amount=10, category="Food", description="Groceries"))
    results = repo.list_entries(search="lunch")
    assert len(results) == 1
    assert "Lunch" in results[0].description


def test_categories_returns_sorted_distinct_list(repo):
    repo.add(Entry(amount=10, category="Transport"))
    repo.add(Entry(amount=10, category="Food"))
    repo.add(Entry(amount=10, category="Food"))
    assert repo.categories() == ["Food", "Transport"]


def test_clear_removes_all_entries(repo):
    repo.add(Entry(amount=10, category="Food"))
    repo.add(Entry(amount=10, category="Transport"))
    repo.clear()
    assert repo.list_entries() == []


def test_data_persists_across_repository_instances(tmp_path):
    from expense_tracker.storage import ExpenseRepository

    db_path = tmp_path / "persist.db"
    repo1 = ExpenseRepository(db_path)
    repo1.add(Entry(amount=42, category="Food"))

    repo2 = ExpenseRepository(db_path)
    entries = repo2.list_entries()
    assert len(entries) == 1
    assert entries[0].amount == 42
