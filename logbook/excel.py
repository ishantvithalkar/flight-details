from calendar import month_name
from datetime import date, datetime, time, timedelta
from io import BytesIO

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .models import FlightEntry, FlightInput


TYPE_COLUMNS = {
    "day_dual": 9,
    "day_pilot": 10,
    "day_copilot": 11,
    "night_dual": 12,
    "night_pilot": 13,
    "night_copilot": 14,
    "nvg": 15,
    "if_actual": 16,
    "if_simulated": 17,
    "instrument_day": 18,
    "instrument_night": 19,
    "wso": 20,
}


def entries_to_excel(entries: list[FlightEntry]) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Sheet1"
    _create_report_headers(sheet)

    for row_number, entry in enumerate(entries, start=4):
        sheet.cell(row_number, 1, entry.flight_date.year)
        sheet.cell(row_number, 2, month_name[entry.flight_date.month].upper())
        sheet.cell(row_number, 3, entry.flight_date)
        sheet.cell(row_number, 4, entry.aircraft_type)
        sheet.cell(row_number, 5, entry.tail_number)
        sheet.cell(row_number, 6, entry.pilot)
        sheet.cell(row_number, 7, entry.copilot)
        sheet.cell(row_number, 8, entry.sortie_remarks)
        duration_cell = sheet.cell(
            row_number,
            TYPE_COLUMNS[entry.flight_type],
            entry.duration_minutes / 1440,
        )
        duration_cell.number_format = "[h]:mm"
        for column in range(1, 21):
            sheet.cell(row_number, column).border = _thin_border()
            sheet.cell(row_number, column).alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True,
            )
        sheet.cell(row_number, 3).number_format = "dd-mmm-yyyy"

    _set_report_widths(sheet)
    sheet.freeze_panes = "A4"

    form = workbook.create_sheet("Sheet2")
    labels = (
        "ENTER FLIGHT DETAILS",
        "YEAR",
        "MONTH",
        "DATE",
        "AIRCRAFT",
        "TAIL NO.",
        "PILOT",
        "CO-PILOT",
        "REMARKS",
        "HRS FLOWN",
        "TYPE OF FLG",
    )
    for row_number, label in enumerate(labels, start=1):
        form.cell(row_number, 1, label)
    form.column_dimensions["A"].width = 24
    form.column_dimensions["B"].width = 34
    form["A1"].font = Font(bold=True, size=14)

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def parse_excel(file: BytesIO) -> tuple[list[FlightInput], list[str]]:
    workbook = load_workbook(file, data_only=True)
    if "Sheet1" not in workbook.sheetnames:
        raise ValueError("The workbook must contain a Sheet1 flight report.")
    sheet = workbook["Sheet1"]
    entries: list[FlightInput] = []
    errors: list[str] = []
    for row_number in range(4, sheet.max_row + 1):
        values = [sheet.cell(row_number, column).value for column in range(1, 21)]
        if not any(value not in (None, "") for value in values):
            continue
        if (
            not any(value not in (None, "") for value in values[:8])
            and not any(_duration_to_minutes(value) for value in values[8:])
        ):
            continue
        try:
            base = _parse_base_fields(values)
            found_duration = False
            for flight_type, column in TYPE_COLUMNS.items():
                minutes = _duration_to_minutes(values[column - 1])
                if minutes:
                    found_duration = True
                    entry = FlightInput(
                        **base,
                        duration_minutes=minutes,
                        flight_type=flight_type,
                    )
                    entry.validate()
                    entries.append(entry)
            if not found_duration:
                raise ValueError("No flying duration was entered in columns I–T.")
        except (TypeError, ValueError) as error:
            errors.append(f"Row {row_number}: {error}")
    return entries, errors


def _parse_base_fields(values: list[object]) -> dict[str, object]:
    flight_date = _parse_date(values[0], values[1], values[2])
    return {
        "flight_date": flight_date,
        "aircraft_type": _text(values[3]),
        "tail_number": _text(values[4]),
        "pilot": _text(values[5]),
        "copilot": _text(values[6]),
        "sortie_remarks": _text(values[7]),
    }


def _parse_date(year_value: object, month_value: object, date_value: object) -> date:
    if isinstance(date_value, datetime):
        return date_value.date()
    if isinstance(date_value, date):
        return date_value
    if isinstance(date_value, (int, float)):
        year = int(year_value)
        month = _month_number(month_value)
        return date(year, month, int(date_value))
    if isinstance(date_value, str) and date_value.strip():
        parsed = datetime.fromisoformat(date_value.strip())
        return parsed.date()
    raise ValueError("Date is missing or invalid.")


def _month_number(value: object) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    normalized = _text(value).lower()
    for index, name in enumerate(month_name):
        if name and normalized in (name.lower(), name[:3].lower()):
            return index
    raise ValueError("Month is missing or invalid.")


def _duration_to_minutes(value: object) -> int:
    if value in (None, ""):
        return 0
    if isinstance(value, timedelta):
        return round(value.total_seconds() / 60)
    if isinstance(value, time):
        return value.hour * 60 + value.minute
    if isinstance(value, (int, float)):
        return round(float(value) * 1440)
    text = str(value).strip().replace("::", ":")
    if text in ("", "0", "00:00"):
        return 0
    pieces = text.split(":")
    if len(pieces) == 2:
        return int(pieces[0]) * 60 + int(pieces[1])
    raise ValueError(f"Invalid duration '{value}'. Use HH:MM.")


def _text(value: object) -> str:
    return "" if value is None else str(value).strip()


def _create_report_headers(sheet) -> None:
    merges = (
        "A1:A3",
        "B1:B3",
        "C1:C3",
        "D1:E1",
        "D2:D3",
        "E2:E3",
        "F1:F3",
        "G1:G3",
        "H1:H3",
        "I1:T1",
        "I2:K2",
        "L2:N2",
        "O2:O3",
        "P2:Q2",
        "R2:S2",
        "T2:T3",
    )
    for merged_range in merges:
        sheet.merge_cells(merged_range)
    values = {
        "A1": "YEAR",
        "B1": "MONTH",
        "C1": "DATE",
        "D1": "AIRCRAFT",
        "D2": "AIRCRAFT",
        "E2": "NUMBER",
        "F1": "PILOT",
        "G1": "CO-PILOT",
        "H1": "SORTIE REMARKS",
        "I1": "HELICOPTERS",
        "I2": "DAY",
        "L2": "NIGHT",
        "O2": "NVG",
        "P2": "IF",
        "R2": "INSTR FLG",
        "T2": "WSO",
        "I3": "DUAL",
        "J3": "PILOT",
        "K3": "CO-PILOT",
        "L3": "DUAL",
        "M3": "PILOT",
        "N3": "CO-PILOT",
        "P3": "ACTUAL",
        "Q3": "SIMULATED",
        "R3": "DAY",
        "S3": "NIGHT",
    }
    fill = PatternFill("solid", fgColor="D86ACF")
    for coordinate, value in values.items():
        sheet[coordinate] = value
    for row in sheet.iter_rows(min_row=1, max_row=3, min_col=1, max_col=20):
        for cell in row:
            cell.fill = fill
            cell.font = Font(bold=True, color="1C1530")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = _thin_border()


def _thin_border() -> Border:
    side = Side(style="thin", color="6E476A")
    return Border(left=side, right=side, top=side, bottom=side)


def _set_report_widths(sheet) -> None:
    widths = (9, 12, 14, 14, 14, 20, 20, 32, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11)
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    for row_number in range(1, 4):
        sheet.row_dimensions[row_number].height = 26
