from datetime import date
from io import BytesIO

import pandas as pd

from logbook.excel import entries_to_excel, parse_excel
from logbook.models import LogbookEntry


def test_parses_valid_excel_rows() -> None:
    frame = pd.DataFrame(
        [
            {
                "Date": "2026-08-24",
                "Title": "Test import",
                "Description": "Imported from workbook.",
                "Category": "Testing",
                "Status": "Completed",
                "Hours": 1.5,
            }
        ]
    )
    workbook = BytesIO()
    frame.to_excel(workbook, index=False)
    workbook.seek(0)

    entries, errors = parse_excel(workbook)

    assert errors == []
    assert entries[0].title == "Test import"
    assert entries[0].entry_date == date(2026, 8, 24)


def test_exports_entries_to_excel() -> None:
    entry = LogbookEntry(
        id=1,
        entry_date=date(2026, 8, 24),
        title="Export entry",
        category="Documentation",
        description="Documented the application.",
        activities="Wrote the guide.",
        observations="Ready to share.",
        status="Completed",
        hours=1,
        tags="docs",
        created_at="2026-08-24 20:00:00",
        updated_at="2026-08-24 20:00:00",
    )

    workbook = entries_to_excel([entry])
    exported = pd.read_excel(BytesIO(workbook))

    assert list(exported["Title"]) == ["Export entry"]
    assert list(exported["Status"]) == ["Completed"]
