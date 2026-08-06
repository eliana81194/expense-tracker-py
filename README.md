# Expense Tracker

A small, professional-grade command-line tool for tracking personal expenses
and income, backed by SQLite. Built with a clean, tested, importable package
layout — not just a script.

[![Tests](https://github.com/<your-username>/expense-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/<your-username>/expense-tracker/actions)

## Features

- Add, edit, delete, and list expense/income entries
- Filter by month, category, type, or description search
- Monthly summary with totals and a category breakdown
- Export to CSV
- Data stored locally in SQLite (`~/.expense_tracker/expenses.db` by default)
- Fully type-hinted, unit-tested (pytest), linted (ruff), and packaged
  (`pyproject.toml`) so it installs like any real Python package

## Install

```bash
git clone https://github.com/<your-username>/expense-tracker.git
cd expense-tracker
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
```

This installs the `expense-tracker` command. Alternatively, run it without
installing via `python -m expense_tracker`.

## Usage

```bash
# Record an expense
expense-tracker add --amount 450 --category Food --description "Groceries" --date 2026-08-01

# Record income
expense-tracker add --amount 50000 --category Salary --type income --date 2026-08-01

# List everything this month
expense-tracker list --month 2026-08

# Search descriptions
expense-tracker list --search groceries

# See totals and a category breakdown
expense-tracker summary --month 2026-08

# Edit an entry
expense-tracker edit 3 --amount 500

# Delete an entry
expense-tracker delete 3

# See all categories you've used
expense-tracker categories

# Export a month to CSV
expense-tracker export august.csv --month 2026-08

# Wipe everything (asks for confirmation)
expense-tracker reset
```

Run `expense-tracker --help` or `expense-tracker <command> --help` for full
options on any command.

### Using a different database file

Every command accepts `--db`, useful for testing or keeping separate ledgers:

```bash
expense-tracker --db work-expenses.db add --amount 20 --category Transport
```

## Project layout

```
expense-tracker/
├── src/expense_tracker/
│   ├── __init__.py       # Public API exports
│   ├── __main__.py       # `python -m expense_tracker`
│   ├── cli.py            # argparse-based CLI
│   ├── models.py         # Entry dataclass + EntryType enum, with validation
│   ├── storage.py        # SQLite repository (CRUD + queries)
│   ├── reports.py        # Summary and category-breakdown calculations
│   └── exceptions.py     # Custom exception types
├── tests/                 # pytest test suite (models, storage, reports, CLI)
├── .github/workflows/     # CI: runs tests + lint on every push
├── pyproject.toml         # Packaging, dependencies, tool config
├── LICENSE
└── README.md
```

## Development

```bash
pip install -e ".[dev]"
pytest --cov=expense_tracker      # run tests with coverage
ruff check .                       # lint
```

## Using it as a library

Because the logic lives in a proper package rather than a script, you can
import and reuse it directly:

```python
from datetime import date
from expense_tracker import Entry, EntryType, ExpenseRepository
from expense_tracker.reports import summarize, category_breakdown

repo = ExpenseRepository("my_expenses.db")
repo.add(Entry(amount=1200, category="Rent", entry_date=date(2026, 8, 1)))

entries = repo.list_entries(month="2026-08")
print(summarize(entries))
print(category_breakdown(entries))
```

## License

MIT — see [LICENSE](LICENSE).
