from __future__ import annotations

from pathlib import Path

import pytest

from expense_tracker.storage import ExpenseRepository


@pytest.fixture()
def repo(tmp_path: Path) -> ExpenseRepository:
    """A repository backed by a fresh, temporary SQLite file per test."""
    return ExpenseRepository(tmp_path / "test_expenses.db")
