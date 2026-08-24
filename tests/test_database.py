from datetime import date

import pytest

from logbook.database import Database
from logbook.models import EntryInput


def make_entry(title: str = "Initial entry") -> EntryInput:
    return EntryInput(
        entry_date=date(2026, 8, 24),
        title=title,
        category="Development",
        description="Built the database layer.",
        activities="Created and tested CRUD operations.",
        observations="All tests passed.",
        status="In Progress",
        hours=2.5,
        tags="python, sqlite",
    )


def test_crud_and_metrics(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()

    entry_id = database.create_entry(make_entry())
    stored = database.get_entry(entry_id)

    assert stored is not None
    assert stored.title == "Initial entry"
    assert database.metrics() == {
        "total": 1,
        "completed": 0,
        "active": 1,
        "hours": 2.5,
    }

    database.update_entry(entry_id, make_entry("Updated entry"))
    assert database.get_entry(entry_id).title == "Updated entry"

    database.delete_entry(entry_id)
    assert database.get_entry(entry_id) is None


def test_filters_entries(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()
    database.create_entry(make_entry("SQLite implementation"))

    assert len(database.list_entries(search="sqlite")) == 1
    assert len(database.list_entries(status="Completed")) == 0
    assert len(database.list_entries(category="Development")) == 1


def test_validation_rejects_invalid_entry(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()
    invalid = make_entry("")

    with pytest.raises(ValueError, match="Title is required"):
        database.create_entry(invalid)


def test_empty_database_metrics_start_at_zero(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()

    assert database.metrics() == {
        "total": 0,
        "completed": 0,
        "active": 0,
        "hours": 0,
    }
