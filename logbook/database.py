import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from .models import EntryInput, LogbookEntry


SCHEMA = """
CREATE TABLE IF NOT EXISTS logbook_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_date TEXT NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Other',
    description TEXT NOT NULL,
    activities TEXT NOT NULL DEFAULT '',
    observations TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Planned'
        CHECK (status IN ('Planned', 'In Progress', 'Completed', 'Blocked')),
    hours REAL NOT NULL DEFAULT 0 CHECK (hours >= 0 AND hours <= 24),
    tags TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_logbook_entry_date
    ON logbook_entries(entry_date DESC);
CREATE INDEX IF NOT EXISTS idx_logbook_status
    ON logbook_entries(status);
CREATE INDEX IF NOT EXISTS idx_logbook_category
    ON logbook_entries(category);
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

    def create_entry(self, entry: EntryInput) -> int:
        entry.validate()
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO logbook_entries (
                    entry_date, title, category, description, activities,
                    observations, status, hours, tags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                self._input_values(entry),
            )
            return int(cursor.lastrowid)

    def update_entry(self, entry_id: int, entry: EntryInput) -> None:
        entry.validate()
        with self.connect() as connection:
            cursor = connection.execute(
                """
                UPDATE logbook_entries
                SET entry_date = ?, title = ?, category = ?, description = ?,
                    activities = ?, observations = ?, status = ?, hours = ?,
                    tags = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (*self._input_values(entry), entry_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Entry not found.")

    def delete_entry(self, entry_id: int) -> None:
        with self.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM logbook_entries WHERE id = ?",
                (entry_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Entry not found.")

    def get_entry(self, entry_id: int) -> LogbookEntry | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM logbook_entries WHERE id = ?",
                (entry_id,),
            ).fetchone()
        return self._to_entry(row) if row else None

    def list_entries(
        self,
        search: str = "",
        status: str = "All",
        category: str = "All",
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[LogbookEntry]:
        conditions: list[str] = []
        parameters: list[str] = []
        if search.strip():
            conditions.append(
                "(title LIKE ? OR description LIKE ? OR activities LIKE ? OR tags LIKE ?)"
            )
            term = f"%{search.strip()}%"
            parameters.extend([term] * 4)
        if status != "All":
            conditions.append("status = ?")
            parameters.append(status)
        if category != "All":
            conditions.append("category = ?")
            parameters.append(category)
        if start_date:
            conditions.append("entry_date >= ?")
            parameters.append(start_date.isoformat())
        if end_date:
            conditions.append("entry_date <= ?")
            parameters.append(end_date.isoformat())
        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        with self.connect() as connection:
            rows = connection.execute(
                f"SELECT * FROM logbook_entries {where} ORDER BY entry_date DESC, id DESC",
                parameters,
            ).fetchall()
        return [self._to_entry(row) for row in rows]

    def metrics(self) -> dict[str, float | int]:
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0)
                        AS completed,
                    COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0)
                        AS active,
                    COALESCE(SUM(hours), 0) AS hours
                FROM logbook_entries
                """
            ).fetchone()
        return {
            "total": int(row["total"]),
            "completed": int(row["completed"]),
            "active": int(row["active"]),
            "hours": float(row["hours"]),
        }

    @staticmethod
    def _input_values(entry: EntryInput) -> tuple[str | float, ...]:
        return (
            entry.entry_date.isoformat(),
            entry.title.strip(),
            entry.category.strip() or "Other",
            entry.description.strip(),
            entry.activities.strip(),
            entry.observations.strip(),
            entry.status,
            entry.hours,
            entry.tags.strip(),
        )

    @staticmethod
    def _to_entry(row: sqlite3.Row) -> LogbookEntry:
        return LogbookEntry(
            id=int(row["id"]),
            entry_date=date.fromisoformat(row["entry_date"]),
            title=str(row["title"]),
            category=str(row["category"]),
            description=str(row["description"]),
            activities=str(row["activities"]),
            observations=str(row["observations"]),
            status=str(row["status"]),
            hours=float(row["hours"]),
            tags=str(row["tags"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )
