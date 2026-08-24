from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st

from logbook.database import Database
from logbook.excel import entries_to_excel, parse_excel
from logbook.models import CATEGORIES, STATUSES, EntryInput, LogbookEntry


st.set_page_config(
    page_title="Project Logbook",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background: #f7f5ef;
    }
    [data-testid="stSidebar"] {
        background: #172b36;
    }
    [data-testid="stSidebar"] * {
        color: #f6f2e8;
    }
    .block-container {
        max-width: 1180px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }
    .eyebrow {
        color: #26756f;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        margin-bottom: 0.35rem;
    }
    .page-title {
        color: #172b36;
        font-size: clamp(2rem, 4vw, 3.25rem);
        font-weight: 750;
        letter-spacing: -0.04em;
        line-height: 1.05;
        margin: 0;
    }
    .page-subtitle {
        color: #63747d;
        font-size: 1rem;
        margin-top: 0.65rem;
        margin-bottom: 2rem;
    }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #dedbd2;
        border-radius: 14px;
        box-shadow: 0 6px 18px rgba(23, 43, 54, 0.05);
        padding: 1.1rem 1.2rem;
    }
    [data-testid="stMetricLabel"] {
        color: #63747d;
    }
    [data-testid="stMetricValue"] {
        color: #172b36;
    }
    .entry-card {
        background: #ffffff;
        border: 1px solid #dedbd2;
        border-left: 4px solid #26756f;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        margin: 0.55rem 0;
    }
    .entry-title {
        color: #172b36;
        font-size: 1.05rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
    }
    .entry-meta {
        color: #63747d;
        font-size: 0.82rem;
    }
    .empty-state {
        background: #fff;
        border: 1px dashed #bac3c4;
        border-radius: 16px;
        color: #63747d;
        padding: 3rem 1.5rem;
        text-align: center;
    }
    div[data-testid="stButton"] button[kind="primary"] {
        background: #26756f;
        border: 1px solid #26756f;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_database() -> Database:
    database = Database()
    database.initialize()
    return database


database = get_database()


def page_header(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="eyebrow">{eyebrow}</div>
        <h1 class="page-title">{title}</h1>
        <p class="page-subtitle">{subtitle}</p>
        """,
        unsafe_allow_html=True,
    )


def entry_input(prefix: str, entry: LogbookEntry | None = None) -> EntryInput:
    first, second = st.columns([1, 2])
    with first:
        entry_date = st.date_input(
            "Date",
            value=entry.entry_date if entry else date.today(),
            key=f"{prefix}_date",
        )
        status_index = STATUSES.index(entry.status) if entry else 0
        status = st.selectbox(
            "Status",
            STATUSES,
            index=status_index,
            key=f"{prefix}_status",
        )
        category_index = CATEGORIES.index(entry.category) if entry and entry.category in CATEGORIES else 0
        category = st.selectbox(
            "Category",
            CATEGORIES,
            index=category_index,
            key=f"{prefix}_category",
        )
        hours = st.number_input(
            "Hours",
            min_value=0.0,
            max_value=24.0,
            step=0.5,
            value=entry.hours if entry else 0.0,
            key=f"{prefix}_hours",
        )
    with second:
        title = st.text_input(
            "Title",
            value=entry.title if entry else "",
            placeholder="Example: Implemented entry validation",
            key=f"{prefix}_title",
        )
        description = st.text_area(
            "Description",
            value=entry.description if entry else "",
            placeholder="Summarize the objective and context.",
            height=112,
            key=f"{prefix}_description",
        )
        activities = st.text_area(
            "Activities performed",
            value=entry.activities if entry else "",
            placeholder="Record the work completed.",
            height=112,
            key=f"{prefix}_activities",
        )
    observations = st.text_area(
        "Observations and outcomes",
        value=entry.observations if entry else "",
        placeholder="Capture results, decisions, blockers, or next steps.",
        key=f"{prefix}_observations",
    )
    tags = st.text_input(
        "Tags",
        value=entry.tags if entry else "",
        placeholder="python, sqlite, testing",
        key=f"{prefix}_tags",
    )
    return EntryInput(
        entry_date=entry_date,
        title=title,
        category=category,
        description=description,
        activities=activities,
        observations=observations,
        status=status,
        hours=float(hours),
        tags=tags,
    )


def dashboard_page() -> None:
    page_header(
        "Project record",
        "Logbook overview",
        "Track progress, working hours, and completed outcomes in one place.",
    )
    metrics = database.metrics()
    columns = st.columns(4)
    columns[0].metric("Total entries", metrics["total"])
    columns[1].metric("In progress", metrics["active"])
    columns[2].metric("Completed", metrics["completed"])
    columns[3].metric("Hours recorded", f'{metrics["hours"]:.1f}')

    st.subheader("Recent activity")
    entries = database.list_entries()[:6]
    if not entries:
        st.markdown(
            """
            <div class="empty-state">
                <strong>No logbook entries yet</strong><br>
                Use “New entry” in the sidebar to record your first activity.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return
    for entry in entries:
        st.markdown(
            f"""
            <div class="entry-card">
                <div class="entry-title">{entry.title}</div>
                <div class="entry-meta">
                    {entry.entry_date:%d %b %Y} · {entry.category} ·
                    {entry.status} · {entry.hours:g} hours
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def create_page() -> None:
    page_header(
        "Create",
        "New logbook entry",
        "Record the activity, effort, observations, and current outcome.",
    )
    with st.form("create_entry", clear_on_submit=True):
        entry = entry_input("create")
        submitted = st.form_submit_button("Save entry", type="primary", use_container_width=True)
    if submitted:
        try:
            entry_id = database.create_entry(entry)
            st.success(f"Entry #{entry_id} saved.")
        except ValueError as error:
            st.error(str(error))


def records_page() -> None:
    page_header(
        "Browse",
        "Logbook records",
        "Search, filter, review, edit, or remove recorded activities.",
    )
    with st.container(border=True):
        search = st.text_input(
            "Search",
            placeholder="Search title, description, activities, or tags",
        )
        first, second, third = st.columns(3)
        status = first.selectbox("Status", ("All", *STATUSES))
        category = second.selectbox("Category", ("All", *CATEGORIES))
        date_range = third.date_input("Date range", value=())
    start_date = date_range[0] if len(date_range) == 2 else None
    end_date = date_range[1] if len(date_range) == 2 else None
    entries = database.list_entries(search, status, category, start_date, end_date)

    st.caption(f"{len(entries)} record{'s' if len(entries) != 1 else ''} found")
    if not entries:
        st.markdown(
            '<div class="empty-state">No records match the selected filters.</div>',
            unsafe_allow_html=True,
        )
        return

    for entry in entries:
        label = f"{entry.entry_date:%d %b %Y}  |  {entry.title}  |  {entry.status}"
        with st.expander(label):
            st.write(entry.description)
            left, right = st.columns(2)
            with left:
                st.markdown("**Activities performed**")
                st.write(entry.activities or "—")
                st.markdown("**Tags**")
                st.write(entry.tags or "—")
            with right:
                st.markdown("**Observations and outcomes**")
                st.write(entry.observations or "—")
                st.markdown("**Details**")
                st.write(f"{entry.category} · {entry.hours:g} hours")
            if st.button("Edit entry", key=f"edit_{entry.id}"):
                st.session_state.edit_entry_id = entry.id
                st.session_state.page = "Edit entry"
                st.rerun()


def edit_page() -> None:
    entry_id = st.session_state.get("edit_entry_id")
    entry = database.get_entry(entry_id) if entry_id else None
    if not entry:
        page_header("Manage", "Entry not selected", "Choose a record before editing.")
        if st.button("Go to records", type="primary"):
            st.session_state.page = "Records"
            st.rerun()
        return

    page_header(
        "Update",
        f"Edit entry #{entry.id}",
        "Update the record or permanently remove it from the logbook.",
    )
    with st.form(f"edit_entry_{entry.id}"):
        updated = entry_input(f"edit_{entry.id}", entry)
        submitted = st.form_submit_button("Save changes", type="primary", use_container_width=True)
    if submitted:
        try:
            database.update_entry(entry.id, updated)
            st.success("Changes saved.")
        except ValueError as error:
            st.error(str(error))

    st.divider()
    st.subheader("Delete entry")
    confirmed = st.checkbox("I understand this action cannot be undone.")
    if st.button("Delete permanently", disabled=not confirmed):
        database.delete_entry(entry.id)
        st.session_state.pop("edit_entry_id", None)
        st.session_state.page = "Records"
        st.rerun()


def data_page() -> None:
    page_header(
        "Data tools",
        "Import and export",
        "Move logbook records between SQLite and an Excel workbook.",
    )
    export_tab, import_tab = st.tabs(("Export", "Import"))
    with export_tab:
        entries = database.list_entries()
        st.write(f"Prepare all **{len(entries)} records** as a formatted Excel workbook.")
        st.download_button(
            "Download Excel workbook",
            data=entries_to_excel(entries),
            file_name=f"logbook-export-{date.today().isoformat()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True,
        )
    with import_tab:
        st.write("Required columns: **Date**, **Title**, and **Description**.")
        upload = st.file_uploader("Choose an Excel workbook", type=("xlsx", "xlsm"))
        if upload:
            try:
                entries, errors = parse_excel(BytesIO(upload.getvalue()))
                st.success(f"{len(entries)} valid rows are ready to import.")
                if errors:
                    with st.expander(f"{len(errors)} rows will be skipped"):
                        for error in errors:
                            st.write(error)
                preview = pd.DataFrame(
                    {
                        "Date": [entry.entry_date for entry in entries],
                        "Title": [entry.title for entry in entries],
                        "Category": [entry.category for entry in entries],
                        "Status": [entry.status for entry in entries],
                        "Hours": [entry.hours for entry in entries],
                    }
                )
                st.dataframe(preview, use_container_width=True, hide_index=True)
                if st.button(
                    f"Import {len(entries)} rows",
                    type="primary",
                    disabled=not entries,
                    use_container_width=True,
                ):
                    for entry in entries:
                        database.create_entry(entry)
                    st.success(f"Imported {len(entries)} entries.")
            except (ValueError, KeyError) as error:
                st.error(str(error))


st.sidebar.markdown("## Project Logbook")
st.sidebar.caption("Streamlit · Python · SQLite")
st.sidebar.divider()
pages = ("Dashboard", "New entry", "Records", "Data tools")
if st.session_state.get("page") not in (*pages, "Edit entry"):
    st.session_state.page = "Dashboard"
selected = st.sidebar.radio(
    "Navigation",
    pages,
    index=pages.index(st.session_state.page) if st.session_state.page in pages else 2,
    label_visibility="collapsed",
)
if selected != st.session_state.get("last_sidebar_page"):
    st.session_state.page = selected
st.session_state.last_sidebar_page = selected

page = st.session_state.page
if page == "Dashboard":
    dashboard_page()
elif page == "New entry":
    create_page()
elif page == "Records":
    records_page()
elif page == "Edit entry":
    edit_page()
else:
    data_page()
