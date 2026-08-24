# Flight Logbook

A Streamlit flight-logbook application modeled on `LOGBOOK NEW.xlsx`, with Python business logic, SQLite persistence, and workbook-compatible import/export.

## Features

- Dashboard with sortie and flying-time totals
- Flight entry form matching the workbook’s Sheet2 fields
- Search, filter, edit, and delete flight records
- Twelve flying categories matching the grouped Sheet1 columns
- Export using the workbook’s multi-row header structure
- Import existing Sheet1 flight rows into normalized SQLite records

## Database schema

The `flight_entries` table stores:

- Flight date
- Aircraft and tail number
- Pilot and co-pilot
- Sortie remarks
- Duration in integer minutes
- Type of flying
- Creation and update timestamps

Year and month are derived from the flight date. Flying time is stored in minutes to prevent rounding errors and exported as Excel `[h]:mm` durations.

Supported types are Day Dual/Pilot/Co-Pilot, Night Dual/Pilot/Co-Pilot, NVG, IF Actual/Simulated, Instrument Flying Day/Night, and WSO.

## Run on macOS

```bash
brew install uv
uv venv
uv pip install streamlit pandas openpyxl
uv run streamlit run app.py
```

Open [http://127.0.0.1:43218](http://127.0.0.1:43218).

The SQLite database is created at `data/logbook.db`.

## Tests

```bash
uv pip install pytest
uv run pytest
```

## Workbook behavior

The export creates:

- `Sheet1`: the grouped 20-column flight report
- `Sheet2`: the `ENTER FLIGHT DETAILS` field list

Import reads flight rows from `Sheet1`. If one report row contains time in multiple flying-category columns, each populated category becomes a normalized database entry.
