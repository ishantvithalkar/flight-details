from datetime import date

import pytest

from logbook.database import Database
from logbook.models import FlightInput


def make_flight(aircraft: str = "Chetak") -> FlightInput:
    return FlightInput(
        flight_date=date(2026, 8, 24),
        aircraft_type=aircraft,
        tail_number="IN-101",
        pilot="Pilot One",
        copilot="Pilot Two",
        sortie_remarks="Training sortie",
        duration_minutes=95,
        flight_type="day_pilot",
    )


def test_crud_and_metrics(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()

    entry_id = database.create_entry(make_flight())
    stored = database.get_entry(entry_id)

    assert stored is not None
    assert stored.aircraft_type == "Chetak"
    assert stored.duration_label == "01:35"
    assert stored.flight_type_label == "Day – Pilot"
    assert database.metrics()["minutes"] == 95

    database.update_entry(entry_id, make_flight("Dhruv"))
    assert database.get_entry(entry_id).aircraft_type == "Dhruv"

    database.delete_entry(entry_id)
    assert database.get_entry(entry_id) is None


def test_searches_and_filters_flights(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()
    database.create_entry(make_flight())

    assert len(database.list_entries(search="IN-101")) == 1
    assert len(database.list_entries(flight_type="night_pilot")) == 0
    assert len(database.list_entries(aircraft_type="Chet")) == 1


def test_validation_rejects_zero_duration(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()
    invalid = FlightInput(
        **{
            **make_flight().__dict__,
            "duration_minutes": 0,
        }
    )

    with pytest.raises(ValueError, match="greater than zero"):
        database.create_entry(invalid)


def test_empty_database_metrics_start_at_zero(tmp_path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()

    assert database.metrics() == {
        "sorties": 0,
        "minutes": 0,
        "month_minutes": 0,
        "night_minutes": 0,
    }
