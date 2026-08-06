"""Expense Tracker — a small, well-tested personal finance CLI.

Public API re-exports for convenient imports, e.g.:

    from expense_tracker import Entry, EntryType, ExpenseRepository
"""

from expense_tracker.exceptions import EntryNotFoundError, ValidationError
from expense_tracker.models import Entry, EntryType
from expense_tracker.storage import ExpenseRepository

__version__ = "0.1.0"

__all__ = [
    "Entry",
    "EntryType",
    "ExpenseRepository",
    "EntryNotFoundError",
    "ValidationError",
    "__version__",
]
