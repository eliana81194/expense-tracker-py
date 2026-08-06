from __future__ import annotations

from pathlib import Path

from expense_tracker.cli import main


def run(db_path: Path, *args: str) -> int:
    return main(["--db", str(db_path)] + list(args))


def test_add_and_list(tmp_path, capsys):
    db = tmp_path / "cli.db"
    assert run(db, "add", "--amount", "100", "--category", "Food",
               "--description", "Lunch", "--date", "2026-08-01") == 0
    out = capsys.readouterr().out
    assert "Added entry #1" in out

    assert run(db, "list") == 0
    out = capsys.readouterr().out
    assert "Food" in out
    assert "Lunch" in out


def test_add_rejects_invalid_amount(tmp_path, capsys):
    db = tmp_path / "cli.db"
    code = run(db, "add", "--amount", "-5", "--category", "Food")
    assert code == 1
    err = capsys.readouterr().err
    assert "Invalid input" in err


def test_edit_updates_entry(tmp_path, capsys):
    db = tmp_path / "cli.db"
    run(db, "add", "--amount", "10", "--category", "Food")
    capsys.readouterr()
    assert run(db, "edit", "1", "--amount", "20") == 0
    run(db, "list")
    out = capsys.readouterr().out
    assert "20.00" in out


def test_delete_with_yes_flag(tmp_path, capsys):
    db = tmp_path / "cli.db"
    run(db, "add", "--amount", "10", "--category", "Food")
    capsys.readouterr()
    assert run(db, "delete", "1", "--yes") == 0
    run(db, "list")
    out = capsys.readouterr().out
    assert "No entries found." in out


def test_delete_missing_entry_returns_error(tmp_path, capsys):
    db = tmp_path / "cli.db"
    code = run(db, "delete", "999", "--yes")
    assert code == 1
    err = capsys.readouterr().err
    assert "Not found" in err


def test_summary_shows_totals(tmp_path, capsys):
    db = tmp_path / "cli.db"
    run(db, "add", "--amount", "100", "--category", "Food", "--date", "2026-08-01")
    run(db, "add", "--amount", "1000", "--category", "Salary",
        "--type", "income", "--date", "2026-08-01")
    capsys.readouterr()
    assert run(db, "summary", "--month", "2026-08") == 0
    out = capsys.readouterr().out
    assert "Total expense: 100.00" in out
    assert "Total income:  1,000.00" in out
    assert "Balance:       900.00" in out


def test_categories_lists_distinct_categories(tmp_path, capsys):
    db = tmp_path / "cli.db"
    run(db, "add", "--amount", "10", "--category", "Food")
    run(db, "add", "--amount", "10", "--category", "Food")
    run(db, "add", "--amount", "10", "--category", "Transport")
    capsys.readouterr()
    assert run(db, "categories") == 0
    out = capsys.readouterr().out
    assert "Food" in out
    assert "Transport" in out


def test_export_writes_csv(tmp_path, capsys):
    db = tmp_path / "cli.db"
    out_csv = tmp_path / "out.csv"
    run(db, "add", "--amount", "10", "--category", "Food", "--date", "2026-08-01")
    capsys.readouterr()
    assert run(db, "export", str(out_csv)) == 0
    content = out_csv.read_text()
    assert "Food" in content
    assert "10.0" in content


def test_reset_with_yes_flag_clears_all(tmp_path, capsys):
    db = tmp_path / "cli.db"
    run(db, "add", "--amount", "10", "--category", "Food")
    capsys.readouterr()
    assert run(db, "reset", "--yes") == 0
    run(db, "list")
    out = capsys.readouterr().out
    assert "No entries found." in out
