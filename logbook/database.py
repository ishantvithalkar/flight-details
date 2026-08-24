import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from .models import FlightEntry, FlightInput


SCHEMA = """
CREATE TABLE IF NOT EXISTS flight_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_date TEXT NOT NULL,
    aircraft_type TEXT NOT NULL,
    tail_number TEXT NOT NULL,
    pilot TEXT NOT NULL,
    copilot TEXT NOT NULL DEFAULT '',
    sortie_remarks TEXT NOT NULL DEFAULT '',
    duration_minutes INTEGER NOT NULL
        CHECK (duration_minutes > 0 AND duration_minutes <= 1440),
    flight_type TEXT NOT NULL
        CHECK (flight_type IN (
            'day_dual', 'day_pilot', 'day_copilot',
            'night_dual', 'night_pilot', 'night_copilot',
            'nvg', 'if_actual', 'if_simulated',
            'instrument_day', 'instrument_night', 'wso'
        )),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_flight_date
    ON flight_entries(flight_date DESC);
CREATE INDEX IF NOT EXISTS idx_flight_aircraft
    ON flight_entries(aircraft_type, tail_number);
CREATE INDEX IF NOT EXISTS idx_flight_pilot
    ON flight_entries(pilot);
CREATE INDEX IF NOT EXISTS idx_flight_type
    ON flight_entries(flight_type);
"""


class Database:
    def __init__(self, path: str | Path = "data/logbook.db") -> None:
        self.path = Path(path)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def create_entry(self, entry: FlightInput) -> int:
        entry.validate()
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO flight_entries (
                    flight_date, aircraft_type, tail_number, pilot, copilot,
                    sortie_remarks, duration_minutes, flight_type
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                self._input_values(entry),
            )
            return int(cursor.lastrowid)

    def update_entry(self, entry_id: int, entry: FlightInput) -> None:
        entry.validate()
        with self.connect() as connection:
            cursor = connection.execute(
                """
                UPDATE flight_entries
                SET flight_date = ?, aircraft_type = ?, tail_number = ?,
                    pilot = ?, copilot = ?, sortie_remarks = ?,
                    duration_minutes = ?, flight_type = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (*self._input_values(entry), entry_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Entry not found.")

    def delete_entry(self, entry_id: int) -> None:
        with self.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM flight_entries WHERE id = ?",
                (entry_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Entry not found.")

    def get_entry(self, entry_id: int) -> FlightEntry | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM flight_entries WHERE id = ?",
                (entry_id,),
            ).fetchone()
        return self._to_entry(row) if row else None

    def list_entries(
        self,
        search: str = "",
        flight_type: str = "All",
        aircraft_type: str = "",
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[FlightEntry]:
        conditions: list[str] = []
        parameters: list[str] = []
        if search.strip():
            conditions.append(
                """
                (aircraft_type LIKE ? OR tail_number LIKE ? OR pilot LIKE ?
                    OR copilot LIKE ? OR sortie_remarks LIKE ?)
                """
            )
            term = f"%{search.strip()}%"
            parameters.extend([term] * 5)
        if flight_type != "All":
            conditions.append("flight_type = ?")
            parameters.append(flight_type)
        if aircraft_type.strip():
            conditions.append("aircraft_type LIKE ?")
            parameters.append(f"%{aircraft_type.strip()}%")
        if start_date:
            conditions.append("flight_date >= ?")
            parameters.append(start_date.isoformat())
        if end_date:
            conditions.append("flight_date <= ?")
            parameters.append(end_date.isoformat())
        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        with self.connect() as connection:
            rows = connection.execute(
                f"SELECT * FROM flight_entries {where} ORDER BY flight_date DESC, id DESC",
                parameters,
            ).fetchall()
        return [self._to_entry(row) for row in rows]

    def metrics(self) -> dict[str, float | int]:
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT
                    COUNT(*) AS sorties,
                    COALESCE(SUM(duration_minutes), 0) AS minutes,
                    COALESCE(SUM(CASE
                        WHEN strftime('%Y-%m', flight_date) = strftime('%Y-%m', 'now')
                        THEN duration_minutes ELSE 0 END), 0) AS month_minutes,
                    COALESCE(SUM(CASE
                        WHEN flight_type IN (
                            'night_dual', 'night_pilot', 'night_copilot', 'nvg'
                        ) THEN duration_minutes ELSE 0 END), 0) AS night_minutes
                FROM flight_entries
                """
            ).fetchone()
        return {
            "sorties": int(row["sorties"]),
            "minutes": int(row["minutes"]),
            "month_minutes": int(row["month_minutes"]),
            "night_minutes": int(row["night_minutes"]),
        }

    @staticmethod
    def _input_values(entry: FlightInput) -> tuple[str | int, ...]:
        return (
            entry.flight_date.isoformat(),
            entry.aircraft_type.strip(),
            entry.tail_number.strip(),
            entry.pilot.strip(),
            entry.copilot.strip(),
            entry.sortie_remarks.strip(),
            entry.duration_minutes,
            entry.flight_type,
        )

    @staticmethod
    def _to_entry(row: sqlite3.Row) -> FlightEntry:
        return FlightEntry(
            id=int(row["id"]),
            flight_date=date.fromisoformat(row["flight_date"]),
            aircraft_type=str(row["aircraft_type"]),
            tail_number=str(row["tail_number"]),
            pilot=str(row["pilot"]),
            copilot=str(row["copilot"]),
            sortie_remarks=str(row["sortie_remarks"]),
            duration_minutes=int(row["duration_minutes"]),
            flight_type=str(row["flight_type"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
