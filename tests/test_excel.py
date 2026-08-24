from datetime import date, timedelta
from io import BytesIO

from openpyxl import load_workbook

from logbook.excel import entries_to_excel, parse_excel
from logbook.models import FlightEntry


def make_entry(flight_type: str = "night_copilot") -> FlightEntry:
    return FlightEntry(
        id=1,
        flight_date=date(2026, 8, 24),
        aircraft_type="Chetak",
        tail_number="IN-101",
        pilot="Pilot One",
        copilot="Pilot Two",
        sortie_remarks="Night training",
        duration_minutes=90,
        flight_type=flight_type,
        created_at="2026-08-24 20:00:00",
        updated_at="2026-08-24 20:00:00",
    )


def test_exports_grouped_workbook_layout() -> None:
    workbook_bytes = entries_to_excel([make_entry()])
    workbook = load_workbook(BytesIO(workbook_bytes), data_only=False)
    report = workbook["Sheet1"]

    assert report["A1"].value == "YEAR"
    assert report["I1"].value == "HELICOPTERS"
    assert report["L2"].value == "NIGHT"
    assert report["N3"].value == "CO-PILOT"
    assert report["D4"].value == "Chetak"
    assert report["N4"].value == timedelta(minutes=90)
    assert report["N4"].number_format == "[h]:mm"
    assert workbook["Sheet2"]["A10"].value == "HRS FLOWN"


def test_imports_grouped_workbook_layout() -> None:
    workbook_bytes = entries_to_excel([make_entry("if_actual")])
    entries, errors = parse_excel(BytesIO(workbook_bytes))

    assert errors == []
    assert len(entries) == 1
    assert entries[0].flight_date == date(2026, 8, 24)
    assert entries[0].flight_type == "if_actual"
    assert entries[0].duration_minutes == 90


def test_imports_multiple_categories_from_one_report_row() -> None:
    workbook_bytes = entries_to_excel([make_entry()])
    workbook = load_workbook(BytesIO(workbook_bytes))
    report = workbook["Sheet1"]
    report["O4"] = 30 / 1440
    report["O4"].number_format = "[h]:mm"
    buffer = BytesIO()
    workbook.save(buffer)

    entries, errors = parse_excel(BytesIO(buffer.getvalue()))

    assert errors == []
    assert {entry.flight_type for entry in entries} == {"night_copilot", "nvg"}


def test_import_ignores_blank_zero_duration_template_row() -> None:
    workbook_bytes = entries_to_excel([])
    workbook = load_workbook(BytesIO(workbook_bytes))
    report = workbook["Sheet1"]
    for column in range(9, 21):
        report.cell(4, column, 0)
        report.cell(4, column).number_format = "[h]:mm"
    buffer = BytesIO()
    workbook.save(buffer)

    entries, errors = parse_excel(BytesIO(buffer.getvalue()))

    assert entries == []
    assert errors == []
