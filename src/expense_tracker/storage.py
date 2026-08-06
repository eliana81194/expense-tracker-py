"""SQLite-backed persistence layer for expense/income entries."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from expense_tracker.exceptions import EntryNotFoundError
from expense_tracker.models import Entry, EntryType

_SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL CHECK (amount > 0),
    category TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    entry_date TEXT NOT NULL,
    entry_type TEXT NOT NULL CHECK (entry_type IN ('expense', 'income'))
);
CREATE INDEX IF NOT EXISTS idx_entries_date ON entries (entry_date);
CREATE INDEX IF NOT EXISTS idx_entries_category ON entries (category);
"""

DEFAULT_DB_PATH = Path.home() / ".expense_tracker" / "expenses.db"


class ExpenseRepository:
    """Repository providing CRUD and query access over a SQLite database.

    Usage:
        repo = ExpenseRepository(Path("expenses.db"))
        entry = repo.add(Entry(amount=1200, category="Rent"))
        repo.list_entries(month="2026-08")
    """

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    # -- Create ------------------------------------------------------
    def add(self, entry: Entry) -> Entry:
        """Insert a new entry and return it with its assigned id."""
        entry.validate()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO entries (amount, category, description, entry_date, entry_type)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    entry.amount,
                    entry.category,
                    entry.description,
                    entry.entry_date.isoformat(),
                    entry.entry_type.value,
                ),
            )
            entry.id = cur.lastrowid
        return entry

    # -- Read ----------------------------------------------------------
    def get(self, entry_id: int) -> Entry:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM entries WHERE id = ?", (entry_id,)
            ).fetchone()
        if row is None:
            raise EntryNotFoundError(entry_id)
        return _row_to_entry(row)

    def list_entries(
        self,
        month: str | None = None,
        category: str | None = None,
        entry_type: EntryType | str | None = None,
        search: str | None = None,
    ) -> list[Entry]:
        """List entries, optionally filtered.

        Args:
            month: ``"YYYY-MM"`` string to restrict results to that month.
            category: Exact category match (case-insensitive).
            entry_type: Restrict to EntryType.EXPENSE or EntryType.INCOME.
            search: Case-insensitive substring match on description.
        """
        query = "SELECT * FROM entries WHERE 1=1"
        params: list[str] = []

        if month:
            query += " AND entry_date LIKE ?"
            params.append(f"{month}%")
        if category:
            query += " AND LOWER(category) = LOWER(?)"
            params.append(category)
        if entry_type:
            value = entry_type.value if isinstance(entry_type, EntryType) else entry_type
            query += " AND entry_type = ?"
            params.append(value)
        if search:
            query += " AND LOWER(description) LIKE LOWER(?)"
            params.append(f"%{search}%")

        query += " ORDER BY entry_date DESC, id DESC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [_row_to_entry(row) for row in rows]

    def categories(self) -> list[str]:
        """Return the distinct categories currently in use, sorted alphabetically."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT category FROM entries ORDER BY category"
            ).fetchall()
        return [row["category"] for row in rows]

    # -- Update --------------------------------------------------------
    def update(self, entry: Entry) -> Entry:
        if entry.id is None:
            raise ValueError("Cannot update an entry that has no id")
        entry.validate()
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE entries
                SET amount = ?, category = ?, description = ?, entry_date = ?, entry_type = ?
                WHERE id = ?
                """,
                (
                    entry.amount,
                    entry.category,
                    entry.description,
                    entry.entry_date.isoformat(),
                    entry.entry_type.value,
                    entry.id,
                ),
            )
        if cur.rowcount == 0:
            raise EntryNotFoundError(entry.id)
        return entry

    # -- Delete ----------------------------------------------------------
    def delete(self, entry_id: int) -> None:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
        if cur.rowcount == 0:
            raise EntryNotFoundError(entry_id)

    def clear(self) -> None:
        """Delete all entries. Mostly useful for tests and the CLI's reset command."""
        with self._connect() as conn:
            conn.execute("DELETE FROM entries")


def _row_to_entry(row: sqlite3.Row) -> Entry:
    return Entry(
        id=row["id"],
        amount=row["amount"],
        category=row["category"],
        description=row["description"],
        entry_date=date.fromisoformat(row["entry_date"]),
        entry_type=EntryType(row["entry_type"]),
    )
