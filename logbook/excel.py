from dataclasses import asdict
from datetime import date, datetime
from io import BytesIO

import pandas as pd

from .models import CATEGORIES, STATUSES, EntryInput, LogbookEntry


EXPORT_COLUMNS = {
    "id": "ID",
    "entry_date": "Date",
    "title": "Title",
    "category": "Category",
    "description": "Description",
    "activities": "Activities",
    "observations": "Observations",
    "status": "Status",
    "hours": "Hours",
    "tags": "Tags",
    "created_at": "Created At",
    "updated_at": "Updated At",
}

IMPORT_COLUMNS = {
    "date": "entry_date",
    "entry date": "entry_date",
    "entry_date": "entry_date",
    "title": "title",
    "category": "category",
    "description": "description",
    "activities": "activities",
    "work performed": "activities",
    "observations": "observations",
    "status": "status",
    "hours": "hours",
    "tags": "tags",
}


def entries_to_excel(entries: list[LogbookEntry]) -> bytes:
    rows = [asdict(entry) for entry in entries]
    frame = pd.DataFrame(rows)
    if frame.empty:
        frame = pd.DataFrame(columns=EXPORT_COLUMNS)
    frame = frame.rename(columns=EXPORT_COLUMNS)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        frame.to_excel(writer, sheet_name="Logbook Entries", index=False)
        worksheet = writer.sheets["Logbook Entries"]
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        for column in worksheet.columns:
            width = min(max(len(str(cell.value or "")) for cell in column) + 2, 45)
            worksheet.column_dimensions[column[0].column_letter].width = width
    return buffer.getvalue()


def parse_excel(file: BytesIO) -> tuple[list[EntryInput], list[str]]:
    frame = pd.read_excel(file)
    normalized = {
        column: IMPORT_COLUMNS.get(str(column).strip().lower())
        for column in frame.columns
    }
    frame = frame.rename(columns={key: value for key, value in normalized.items() if value})
    required = {"entry_date", "title", "description"}
    missing = required - set(frame.columns)
    if missing:
        labels = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {labels}.")

    entries: list[EntryInput] = []
    errors: list[str] = []
    for index, row in frame.iterrows():
        try:
            entry = _row_to_entry(row)
            entry.validate()
            entries.append(entry)
        except (TypeError, ValueError) as error:
            errors.append(f"Row {index + 2}: {error}")
    return entries, errors


def _row_to_entry(row: pd.Series) -> EntryInput:
    raw_date = row.get("entry_date")
    if pd.isna(raw_date):
        raise ValueError("Date is required.")
    if isinstance(raw_date, datetime):
        entry_date = raw_date.date()
    elif isinstance(raw_date, date):
        entry_date = raw_date
    else:
        entry_date = pd.to_datetime(raw_date).date()

    status = _text(row.get("status")) or "Planned"
    category = _text(row.get("category")) or "Other"
    if status not in STATUSES:
        raise ValueError(f"Unknown status '{status}'.")
    if category not in CATEGORIES:
        category = "Other"
    raw_hours = row.get("hours", 0)
    hours = 0.0 if pd.isna(raw_hours) else float(raw_hours)
    return EntryInput(
        entry_date=entry_date,
        title=_text(row.get("title")),
        category=category,
        description=_text(row.get("description")),
        activities=_text(row.get("activities")),
        observations=_text(row.get("observations")),
        status=status,
        hours=hours,
        tags=_text(row.get("tags")),
    )


def _text(value: object) -> str:
    return "" if pd.isna(value) else str(value).strip()
