from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st

from logbook.database import Database
from logbook.excel import entries_to_excel, parse_excel
from logbook.models import FLIGHT_TYPES, FlightEntry, FlightInput


st.set_page_config(
    page_title="Flight Logbook",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] { background: #ffffff; }
    [data-testid="stSidebar"] {
        background: #f7f7f5;
        border-right: 1px solid #e8e8e4;
    }
    [data-testid="stSidebar"] * { color: #252525; }
    .block-container {
        max-width: 1080px;
        padding-top: 2.75rem;
        padding-bottom: 3rem;
    }
    .eyebrow {
        color: #767676;
        font-size: .7rem;
        font-weight: 600;
        letter-spacing: .12em;
        margin-bottom: .45rem;
        text-transform: uppercase;
    }
    .page-title {
        color: #202020;
        font-size: clamp(1.9rem, 4vw, 2.6rem);
        font-weight: 650;
        letter-spacing: -.03em;
        line-height: 1.1;
        margin: 0;
    }
    .page-subtitle {
        color: #6d6d6d;
        font-size: .95rem;
        margin: .6rem 0 2.25rem;
    }
    [data-testid="stMetric"] {
        background: #fafafa;
        border: 1px solid #ebebeb;
        border-radius: 8px;
        padding: .9rem 1rem;
    }
    .flight-card {
        border-bottom: 1px solid #ececec;
        margin: 0;
        padding: 1rem .1rem;
    }
    .flight-title {
        color: #252525;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: .25rem;
    }
    .flight-meta { color: #777; font-size: .82rem; }
    .empty-state {
        border: 1px dashed #d7d7d7;
        border-radius: 8px;
        color: #777;
        padding: 2.5rem 1.5rem;
        text-align: center;
    }
    div[data-testid="stButton"] button[kind="primary"] {
        background: #252525;
        border-color: #252525;
        border-radius: 6px;
    }
    div[data-testid="stForm"],
    div[data-testid="stExpander"],
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #e7e7e7;
        border-radius: 8px;
        box-shadow: none;
    }
    [data-baseweb="input"] > div,
    [data-baseweb="select"] > div,
    [data-baseweb="textarea"] > div {
        border-radius: 6px;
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


def on_nav_change() -> None:
    """Keep the active page in sync with the sidebar radio."""
    st.session_state.page = st.session_state.nav


def page_header(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="eyebrow">{eyebrow}</div>
        <h1 class="page-title">{title}</h1>
        <p class="page-subtitle">{subtitle}</p>
        """,
        unsafe_allow_html=True,
    )


def duration_text(minutes: int) -> str:
    hours, remainder = divmod(minutes, 60)
    return f"{hours:02d}:{remainder:02d}"


def flight_input(prefix: str, entry: FlightEntry | None = None) -> FlightInput:
    left, right = st.columns(2)
    with left:
        flight_date = st.date_input(
            "Date",
            value=entry.flight_date if entry else date.today(),
            key=f"{prefix}_date",
        )
        aircraft_type = st.text_input(
            "Aircraft",
            value=entry.aircraft_type if entry else "",
            placeholder="Aircraft type or model",
            key=f"{prefix}_aircraft",
        )
        tail_number = st.text_input(
            "Tail number",
            value=entry.tail_number if entry else "",
            placeholder="Aircraft registration or number",
            key=f"{prefix}_tail",
        )
        pilot = st.text_input(
            "Pilot",
            value=entry.pilot if entry else "",
            key=f"{prefix}_pilot",
        )
    with right:
        copilot = st.text_input(
            "Co-pilot",
            value=entry.copilot if entry else "",
            key=f"{prefix}_copilot",
        )
        type_codes = tuple(FLIGHT_TYPES)
        selected_index = type_codes.index(entry.flight_type) if entry else 0
        flight_type = st.selectbox(
            "Type of flying",
            type_codes,
            index=selected_index,
            format_func=lambda code: FLIGHT_TYPES[code],
            key=f"{prefix}_type",
        )
        default_hours, default_minutes = divmod(entry.duration_minutes, 60) if entry else (0, 0)
        duration_columns = st.columns(2)
        hours = duration_columns[0].number_input(
            "Hours flown",
            min_value=0,
            max_value=24,
            value=default_hours,
            step=1,
            key=f"{prefix}_hours",
        )
        minutes = duration_columns[1].number_input(
            "Minutes",
            min_value=0,
            max_value=59,
            value=default_minutes,
            step=5,
            key=f"{prefix}_minutes",
        )
    sortie_remarks = st.text_area(
        "Sortie remarks",
        value=entry.sortie_remarks if entry else "",
        placeholder="Mission, route, observations, or other sortie details",
        height=120,
        key=f"{prefix}_remarks",
    )
    return FlightInput(
        flight_date=flight_date,
        aircraft_type=aircraft_type,
        tail_number=tail_number,
        pilot=pilot,
        copilot=copilot,
        sortie_remarks=sortie_remarks,
        duration_minutes=int(hours) * 60 + int(minutes),
        flight_type=flight_type,
    )


def dashboard_page() -> None:
    page_header(
        "Aviation record",
        "Flight logbook",
        "A clear record of sorties, flight categories, aircraft, crew, and flying hours.",
    )
    metrics = database.metrics()
    columns = st.columns(4)
    columns[0].metric("Total sorties", metrics["sorties"])
    columns[1].metric("Total flying", duration_text(int(metrics["minutes"])))
    columns[2].metric("This month", duration_text(int(metrics["month_minutes"])))
    columns[3].metric("Night + NVG", duration_text(int(metrics["night_minutes"])))

    st.subheader("Recent sorties")
    entries = database.list_entries()[:7]
    if not entries:
        st.markdown(
            """
            <div class="empty-state">
                <strong>No flight entries recorded</strong><br>
                Use “Enter flight” to create the first sortie record.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return
    for entry in entries:
        st.markdown(
            f"""
            <div class="flight-card">
                <div class="flight-title">
                    {entry.aircraft_type} · {entry.tail_number}
                </div>
                <div class="flight-meta">
                    {entry.flight_date:%d %b %Y} · {entry.pilot} ·
                    {entry.flight_type_label} · {entry.duration_label}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def create_page() -> None:
    page_header(
        "Enter flight details",
        "Record a sortie",
        "Fields follow the input structure in Sheet2 of LOGBOOK NEW.xlsx.",
    )
    with st.form("create_flight", clear_on_submit=True):
        entry = flight_input("create")
        submitted = st.form_submit_button(
            "Save flight entry",
            type="primary",
            use_container_width=True,
        )
    if submitted:
        try:
            entry_id = database.create_entry(entry)
            st.success(f"Flight entry #{entry_id} saved.")
        except ValueError as error:
            st.error(str(error))


def records_page() -> None:
    page_header(
        "Flight records",
        "Review sorties",
        "Search by aircraft, tail number, pilot, co-pilot, or sortie remarks.",
    )
    with st.container(border=True):
        search = st.text_input("Search", placeholder="Aircraft, crew, tail number, or remarks")
        first, second, third = st.columns(3)
        type_codes = ("All", *FLIGHT_TYPES)
        flight_type = first.selectbox(
            "Type of flying",
            type_codes,
            format_func=lambda code: "All types" if code == "All" else FLIGHT_TYPES[code],
        )
        aircraft = second.text_input("Aircraft filter")
        date_range = third.date_input("Date range", value=())
    start_date = date_range[0] if len(date_range) == 2 else None
    end_date = date_range[1] if len(date_range) == 2 else None
    entries = database.list_entries(search, flight_type, aircraft, start_date, end_date)
    st.caption(f"{len(entries)} flight record{'s' if len(entries) != 1 else ''}")

    if not entries:
        st.markdown(
            '<div class="empty-state">No flight records match these filters.</div>',
            unsafe_allow_html=True,
        )
        return
    for entry in entries:
        label = (
            f"{entry.flight_date:%d %b %Y}  |  {entry.aircraft_type} "
            f"{entry.tail_number}  |  {entry.duration_label}"
        )
        with st.expander(label):
            left, right = st.columns(2)
            left.markdown(f"**Pilot:** {entry.pilot}")
            left.markdown(f"**Co-pilot:** {entry.copilot or '—'}")
            right.markdown(f"**Type:** {entry.flight_type_label}")
            right.markdown(f"**Hours flown:** {entry.duration_label}")
            st.markdown("**Sortie remarks**")
            st.write(entry.sortie_remarks or "—")
            if st.button("Edit flight", key=f"edit_{entry.id}"):
                st.session_state.edit_entry_id = entry.id
                st.session_state.page = "Edit flight"
                st.session_state.nav = "Flight records"
                st.rerun()


def edit_page() -> None:
    entry_id = st.session_state.get("edit_entry_id")
    entry = database.get_entry(entry_id) if entry_id else None
    if not entry:
        page_header("Manage", "Flight not selected", "Choose a record before editing.")
        if st.button("Go to flight records", type="primary"):
            st.session_state.page = "Flight records"
            st.session_state.nav = "Flight records"
            st.rerun()
        return
    page_header(
        "Update flight",
        f"Edit flight #{entry.id}",
        "Change the sortie details or remove the record.",
    )
    with st.form(f"edit_flight_{entry.id}"):
        updated = flight_input(f"edit_{entry.id}", entry)
        submitted = st.form_submit_button(
            "Save changes",
            type="primary",
            use_container_width=True,
        )
    if submitted:
        try:
            database.update_entry(entry.id, updated)
            st.success("Flight entry updated.")
        except ValueError as error:
            st.error(str(error))

    st.divider()
    st.subheader("Delete flight")
    confirmed = st.checkbox("I understand this action cannot be undone.")
    if st.button("Delete permanently", disabled=not confirmed):
        database.delete_entry(entry.id)
        st.session_state.pop("edit_entry_id", None)
        st.session_state.page = "Flight records"
        st.session_state.nav = "Flight records"
        st.rerun()


def data_page() -> None:
    page_header(
        "Workbook tools",
        "LOGBOOK NEW.xlsx",
        "Export the exact Sheet1 report layout or import existing flight rows.",
    )
    export_tab, import_tab = st.tabs(("Export workbook", "Import workbook"))
    with export_tab:
        entries = database.list_entries()
        st.write(
            f"Generate **{len(entries)} flight records** with the grouped "
            "Day, Night, NVG, IF, Instrument Flying, and WSO columns."
        )
        st.download_button(
            "Download LOGBOOK NEW.xlsx",
            data=entries_to_excel(entries),
            file_name="LOGBOOK NEW.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True,
        )
    with import_tab:
        st.write("Upload a workbook using the grouped Sheet1 format.")
        upload = st.file_uploader("Choose workbook", type=("xlsx", "xlsm"))
        if upload:
            try:
                entries, errors = parse_excel(BytesIO(upload.getvalue()))
                st.success(f"{len(entries)} categorized flight rows are ready.")
                if errors:
                    with st.expander(f"{len(errors)} rows will be skipped"):
                        for error in errors:
                            st.write(error)
                preview = pd.DataFrame(
                    {
                        "Date": [entry.flight_date for entry in entries],
                        "Aircraft": [entry.aircraft_type for entry in entries],
                        "Tail No.": [entry.tail_number for entry in entries],
                        "Pilot": [entry.pilot for entry in entries],
                        "Type": [FLIGHT_TYPES[entry.flight_type] for entry in entries],
                        "Hrs Flown": [duration_text(entry.duration_minutes) for entry in entries],
                    }
                )
                st.dataframe(preview, use_container_width=True, hide_index=True)
                if st.button(
                    f"Import {len(entries)} flight rows",
                    type="primary",
                    disabled=not entries,
                    use_container_width=True,
                ):
                    for entry in entries:
                        database.create_entry(entry)
                    st.success(f"Imported {len(entries)} flight entries.")
            except (KeyError, TypeError, ValueError) as error:
                st.error(str(error))


st.sidebar.markdown("## Flight Logbook")
st.sidebar.caption("Streamlit · Python · SQLite")
st.sidebar.divider()
pages = ("Dashboard", "Enter flight", "Flight records", "Workbook tools")
if st.session_state.get("page") not in (*pages, "Edit flight"):
    st.session_state.page = "Dashboard"
if "nav" not in st.session_state:
    st.session_state.nav = (
        st.session_state.page if st.session_state.page in pages else "Flight records"
    )

st.sidebar.radio(
    "Navigation",
    pages,
    key="nav",
    on_change=on_nav_change,
    label_visibility="collapsed",
)

page = st.session_state.page
if page == "Dashboard":
    dashboard_page()
elif page == "Enter flight":
    create_page()
elif page == "Flight records":
    records_page()
elif page == "Edit flight":
    edit_page()
else:
    data_page()
