"""Command-line interface for expense_tracker.

Run ``expense-tracker --help`` (after installing) or
``python -m expense_tracker --help`` for full usage.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from expense_tracker.exceptions import EntryNotFoundError, ValidationError
from expense_tracker.models import Entry, EntryType
from expense_tracker.reports import category_breakdown, summarize
from expense_tracker.storage import DEFAULT_DB_PATH, ExpenseRepository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense-tracker",
        description="A simple, professional personal expense tracker.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to the SQLite database file (default: {DEFAULT_DB_PATH})",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Record a new expense or income entry")
    add_p.add_argument("--amount", type=float, required=True, help="Positive amount")
    add_p.add_argument("--category", required=True, help="e.g. Food, Rent, Salary")
    add_p.add_argument("--description", default="", help="Short note about the entry")
    add_p.add_argument(
        "--date",
        dest="entry_date",
        default=date.today().isoformat(),
        help="YYYY-MM-DD (default: today)",
    )
    add_p.add_argument(
        "--type",
        dest="entry_type",
        choices=[t.value for t in EntryType],
        default=EntryType.EXPENSE.value,
        help="expense or income (default: expense)",
    )

    list_p = sub.add_parser("list", help="List entries, optionally filtered")
    list_p.add_argument("--month", help="Restrict to YYYY-MM")
    list_p.add_argument("--category", help="Restrict to an exact category")
    list_p.add_argument("--type", dest="entry_type", choices=[t.value for t in EntryType])
    list_p.add_argument("--search", help="Substring match on description")

    edit_p = sub.add_parser("edit", help="Edit an existing entry by id")
    edit_p.add_argument("id", type=int)
    edit_p.add_argument("--amount", type=float)
    edit_p.add_argument("--category")
    edit_p.add_argument("--description")
    edit_p.add_argument("--date", dest="entry_date")
    edit_p.add_argument("--type", dest="entry_type", choices=[t.value for t in EntryType])

    delete_p = sub.add_parser("delete", help="Delete an entry by id")
    delete_p.add_argument("id", type=int)
    delete_p.add_argument("--yes", action="store_true", help="Skip confirmation prompt")

    summary_p = sub.add_parser("summary", help="Show totals and category breakdown")
    summary_p.add_argument("--month", help="Restrict to YYYY-MM (default: current month)")

    sub.add_parser("categories", help="List all categories in use")

    export_p = sub.add_parser("export", help="Export entries to a CSV file")
    export_p.add_argument("path", type=Path, help="Output CSV file path")
    export_p.add_argument("--month", help="Restrict to YYYY-MM")

    reset_p = sub.add_parser("reset", help="Delete ALL entries")
    reset_p.add_argument("--yes", action="store_true", help="Skip confirmation prompt")

    return parser


def _print_table(rows: list[Entry]) -> None:
    if not rows:
        print("No entries found.")
        return
    header = f"{'ID':>4}  {'DATE':<10}  {'TYPE':<7}  {'CATEGORY':<15}  {'AMOUNT':>10}  DESCRIPTION"
    print(header)
    print("-" * len(header))
    for e in rows:
        sign = "-" if e.entry_type is EntryType.EXPENSE else "+"
        print(
            f"{e.id:>4}  {e.entry_date.isoformat():<10}  {e.entry_type.value:<7}  "
            f"{e.category:<15}  {sign}{e.amount:>9,.2f}  {e.description}"
        )


def _current_month() -> str:
    return date.today().isoformat()[:7]


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    repo = ExpenseRepository(args.db)

    try:
        if args.command == "add":
            entry = Entry(
                amount=args.amount,
                category=args.category,
                description=args.description,
                entry_date=date.fromisoformat(args.entry_date),
                entry_type=EntryType(args.entry_type),
            )
            saved = repo.add(entry)
            print(f"Added entry #{saved.id}: {saved.entry_type.value} of {saved.amount:.2f} "
                  f"in '{saved.category}' on {saved.entry_date.isoformat()}")

        elif args.command == "list":
            entries = repo.list_entries(
                month=args.month,
                category=args.category,
                entry_type=args.entry_type,
                search=args.search,
            )
            _print_table(entries)

        elif args.command == "edit":
            entry = repo.get(args.id)
            if args.amount is not None:
                entry.amount = args.amount
            if args.category is not None:
                entry.category = args.category
            if args.description is not None:
                entry.description = args.description
            if args.entry_date is not None:
                entry.entry_date = date.fromisoformat(args.entry_date)
            if args.entry_type is not None:
                entry.entry_type = EntryType(args.entry_type)
            entry.validate()
            repo.update(entry)
            print(f"Updated entry #{entry.id}")

        elif args.command == "delete":
            if not args.yes:
                confirm = input(f"Delete entry #{args.id}? [y/N] ").strip().lower()
                if confirm != "y":
                    print("Cancelled.")
                    return 0
            repo.delete(args.id)
            print(f"Deleted entry #{args.id}")

        elif args.command == "summary":
            month = args.month or _current_month()
            entries = repo.list_entries(month=month)
            totals = summarize(entries)
            print(f"Summary for {month}")
            print(f"  Total expense: {totals.total_expense:,.2f}")
            print(f"  Total income:  {totals.total_income:,.2f}")
            print(f"  Balance:       {totals.balance:,.2f}")
            breakdown = category_breakdown(entries)
            if breakdown:
                print("\nBy category:")
                for share in breakdown:
                    print(f"  {share.category:<15} {share.amount:>10,.2f}  ({share.percent:5.1f}%)")

        elif args.command == "categories":
            cats = repo.categories()
            if cats:
                for c in cats:
                    print(c)
            else:
                print("No categories yet — add an entry first.")

        elif args.command == "export":
            entries = repo.list_entries(month=args.month)
            with args.path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["id", "date", "type", "category", "amount", "description"])
                for e in entries:
                    writer.writerow([
                        e.id, e.entry_date.isoformat(), e.entry_type.value,
                        e.category, e.amount, e.description,
                    ])
            print(f"Exported {len(entries)} entries to {args.path}")

        elif args.command == "reset":
            if not args.yes:
                confirm = input("This will delete ALL entries. Continue? [y/N] ").strip().lower()
                if confirm != "y":
                    print("Cancelled.")
                    return 0
            repo.clear()
            print("All entries deleted.")

        return 0

    except ValidationError as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 1
    except EntryNotFoundError as exc:
        print(f"Not found: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
