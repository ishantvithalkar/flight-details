# Project Logbook

A complete Streamlit logbook application with Python business logic, SQLite persistence, and Excel import/export.

## Features

- Dashboard metrics and recent activity
- Create, search, filter, edit, and delete logbook entries
- SQLite transactions, validation, and indexed queries
- Excel workbook import with row validation
- Formatted Excel export
- Responsive Streamlit interface

## Database schema

The `logbook_entries` table stores:

- Date, title, category, and description
- Activities, observations, status, hours, and tags
- Automatic creation and update timestamps

The SQLite database is created at `data/logbook.db` on first launch.

## Run on macOS

Install `uv`, create the environment, and install dependencies:

```bash
brew install uv
uv venv
uv pip install streamlit pandas openpyxl
```

Launch the application:

```bash
uv run streamlit run app.py
```

Open [http://127.0.0.1:43218](http://127.0.0.1:43218) if you use the project port:

```bash
uv run streamlit run app.py --server.port 43218
```

## Tests

```bash
uv pip install pytest
uv run pytest
```

## Excel import format

Required columns are `Date`, `Title`, and `Description`. Optional columns are `Category`, `Activities`, `Observations`, `Status`, `Hours`, and `Tags`.

The original `LOGBOOK NEW.xlsx` was not available in the build environment. The importer accepts the generic format above and can be mapped to the workbook’s exact columns once it is uploaded.

## Architecture diagram

The interactive reference diagram remains available through the Vite project:

```bash
npm install
npm run dev
```

The static diagram is stored at `public/streamlit-architecture-diagram.png`.
