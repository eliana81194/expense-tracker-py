"""Custom exceptions raised by the expense_tracker package."""

from __future__ import annotations


class ExpenseTrackerError(Exception):
    """Base class for all expense_tracker errors."""


class ValidationError(ExpenseTrackerError):
    """Raised when entry data fails validation (bad amount, date, etc.)."""


class EntryNotFoundError(ExpenseTrackerError):
    """Raised when an entry id does not exist in storage."""

    def __init__(self, entry_id: int) -> None:
        self.entry_id = entry_id
        super().__init__(f"No entry found with id={entry_id}")
