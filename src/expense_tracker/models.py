"""Domain models for the expense tracker."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum

from expense_tracker.exceptions import ValidationError


class EntryType(str, Enum):
    """Whether a ledger entry represents money going out or coming in."""

    EXPENSE = "expense"
    INCOME = "income"


@dataclass(slots=True)
class Entry:
    """A single financial entry (an expense or a piece of income).

    Attributes:
        amount: Positive amount of money, in the user's chosen currency unit.
        category: Free-form category label, e.g. "Food", "Rent".
        description: Short human-readable note about the entry.
        entry_date: The calendar date the entry applies to.
        entry_type: Whether this is an EXPENSE or INCOME.
        id: Database primary key. ``None`` until the entry has been saved.
    """

    amount: float
    category: str
    description: str = ""
    entry_date: date = field(default_factory=date.today)
    entry_type: EntryType = EntryType.EXPENSE
    id: int | None = None

    def __post_init__(self) -> None:
        self.validate()
        # Normalize category casing/whitespace for consistent grouping.
        self.category = self.category.strip().title()
        self.description = self.description.strip()
        if isinstance(self.entry_type, str):
            self.entry_type = EntryType(self.entry_type)

    def validate(self) -> None:
        """Raise ValidationError if the entry's data is not usable."""
        if self.amount is None or self.amount <= 0:
            raise ValidationError("amount must be a positive number")
        if not self.category or not self.category.strip():
            raise ValidationError("category must not be empty")
        if not isinstance(self.entry_date, date):
            raise ValidationError("entry_date must be a date instance")

    @property
    def signed_amount(self) -> float:
        """Amount as a signed float: negative for expenses, positive for income."""
        return -self.amount if self.entry_type is EntryType.EXPENSE else self.amount

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "entry_date": self.entry_date.isoformat(),
            "entry_type": self.entry_type.value,
        }
