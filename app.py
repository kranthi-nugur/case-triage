"""Case triage portal. Reads the sample CSV and never changes it."""

from pathlib import Path

import pandas as pd
import streamlit as st

from allocation import load_staff, show_allocation, show_intake, team_capacity
from branding import show_banner
from case_page import show_case_page
from reports import show_reports
from rules import show_rules

DATA_FILE = Path(__file__).parent / "data" / "cases_intake.csv"

CASE_LISTS = [
    "Residential tenancies",
    "Civil claims",
    "Guardianship",
    "Planning & environment",
    "Human rights",
]
LODGED_VIA = ["Online portal", "Email / paper", "Referral (agency)"]
PENDING = ["Awaiting triage", "Needs more info"]
VULNERABILITY_FLAGS = {"Safety", "Interpreter", "Capacity"}
DUE_IN_48H = ["Today", "Tomorrow", "2 days"]
PRIORITY_COLOURS = {
    "P1": "background-color: #fde2e1; color: #a61b12; font-weight: bold",
    "P2": "background-color: #fdf0c8; color: #8a4b08; font-weight: bold",
    "P3": "background-color: #d6e9fb; color: #1c4fa0; font-weight: bold",
    "P4": "background-color: #eef0f3; color: #374151; font-weight: bold",
}

SCORING_WEIGHTS = {
    "Urgency / statutory deadline": 35,
    "Vulnerability & safety": 25,
    "Case age & SLA risk": 25,
    "Complexity": 15,
}


def load_cases():
    # keep_default_na=False stops the word "None" in the flags column being read as blank
    return pd.read_csv(DATA_FILE, keep_default_na=False)


def queue_filters(cases):
    """Return each queue's name and the cases that belong in it."""
    pending = cases["queue_status"].isin(PENDING)
    vulnerable = cases["flags"].apply(
        lambda flags: bool(VULNERABILITY_FLAGS & set(flags.split(";")))
    ).astype(bool)  # stays true/false even when there are no cases
    return {
        "Awaiting triage": cases[cases["queue_status"] == "Awaiting triage"],
        "Urgent (P1)": cases[pending & (cases["priority"] == "P1")],
        "Vulnerability flagged": cases[pending & vulnerable],
        "SLA at risk": cases[pending & cases["sla_due"].isin(DUE_IN_48H)],
        "Needs more info": cases[cases["queue_status"] == "Needs more info"],
        "Triaged today": cases[cases["queue_status"] == "Triaged today"],
        "All pending": cases[pending],
    }


st.set_page_config(page_title="Casework · Triage", layout="wide")
cases = load_cases()
show_banner()

# A web address ending in ?case=... shows that case on its own page
if "case" in st.query_params:
    show_case_page(cases, st.query_params["case"])
    st.stop()

# ---------- Left navigation ----------
with st.sidebar:
    queue_area = st.container()  # filled in below, once we know the counts

    st.subheader("Case list")
    chosen_lists = [
        name
        for name in CASE_LISTS
        if st.checkbox(
            f"{name} ({((cases['case_list'] == name) & cases['queue_status'].isin(PENDING)).sum()} pending)",
            value=name != "Human rights",
            key=f"list_{name}",
        )
    ]

    st.subheader("Lodged via")
    chosen_channels = [
        name for name in LODGED_VIA if st.checkbox(name, value=True, key=f"via_{name}")
    ]

filtered = cases[
    cases["case_list"].isin(chosen_lists) & cases["lodged_via"].isin(chosen_channels)
]
queues = queue_filters(filtered)

with queue_area:
    st.subheader("Queues")
    queue = st.radio(
        "Queues",
        list(queues),
        format_func=lambda name: f"{name} ({len(queues[name])})",
        label_visibility="collapsed",
        key="queue",
    )

# ---------- Top tabs ----------
tab_queue, tab_intake, tab_allocation, tab_rules, tab_reports = st.tabs(
    ["Triage queue", "Intake", "Allocation", "Rules", "Reports"]
)

with tab_queue:
    main, side = st.columns([3.3, 1], gap="medium")

    with main:
        st.header("Triage queue")
        st.caption(
            "Ranked by priority, then triage score. Suggested routes are a guide only: "
            "a person makes the decision. Sample data."
        )

        urgent = queues["Urgent (P1)"]
        due_soon = queues["SLA at risk"]
        cards = st.columns(5)
        cards[0].metric("Awaiting triage", len(queues["Awaiting triage"]), border=True)
        cards[1].container(key="card_urgent").metric("Urgent (P1)", len(urgent), border=True)
        cards[2].container(key="card_sla").metric("SLA due in 48h", len(due_soon), border=True)
        cards[3].metric("Vulnerability flags", len(queues["Vulnerability flagged"]), border=True)
        # only triaged cases have a number here; blank ones are skipped
        timings = pd.to_numeric(filtered["days_to_triage"], errors="coerce").dropna()
        average = f"{timings.mean():.1f}d" if len(timings) else "–"
        cards[4].metric("Avg time to triage", average, border=True)
        st.caption(f"Average time to triage is based on {len(timings)} triaged case(s).")

        search = st.text_input(
            "Search", placeholder="Search case no., matter or application text"
        ).strip()

        shown = queues[queue]
        if search:
            text = shown["case_id"] + " " + shown["matter_title"] + " " + shown["raw_application_text"]
            shown = shown[text.str.contains(search, case=False, regex=False)]
        shown = shown.sort_values(["priority", "triage_score"], ascending=[True, False])

        st.subheader(f"{queue}: {len(shown)} case(s)")

        if shown.empty:
            st.info("No cases match. Try another queue or tick more boxes on the left.")
        else:
            table = pd.DataFrame(
                {
                    "Priority": shown["priority"].replace({"P1": "P1 Urgent"}),
                    "Case no.": "?case=" + shown["case_id"],  # shown as just the number
                    "Matter": shown["matter_title"],
                    "SLA due": shown["sla_due"],
                    "Score": shown["triage_score"],
                    "Suggested route": shown["suggested_route"],
                    "Flags": shown["flags"].str.replace(";", ", "),
                    "List": shown["case_list"],
                }
            )
            styled = table.style.map(
                lambda value: PRIORITY_COLOURS.get(value[:2], ""), subset=["Priority"]
            )
            st.caption("Click a case number to open it on its own page.")
            st.dataframe(
                styled,
                hide_index=True,
                height="content",  # show every row without an inner scrollbar
                column_config={
                    "Case no.": st.column_config.LinkColumn(display_text=r"\?case=(.*)")
                },
            )

    with side:
        with st.container(border=True, key="panel_capacity"):
            st.subheader("Team capacity this week")
            for team, percent in team_capacity(load_staff()).items():
                warning = " (near full)" if percent >= 90 else ""
                st.progress(min(percent, 100), text=f"{team}: {percent}%{warning}")
            st.caption("Active cases compared with weekly capacity, from the staff list.")

        with st.container(border=True, key="panel_weights"):
            st.subheader("Scoring weights")
            for factor, weight in SCORING_WEIGHTS.items():
                left, right = st.columns([4, 1])
                left.write(factor)
                right.write(f"**{weight}**")
            st.caption("P1 ≥ 80 · P2 60–79 · P3 40–59 · P4 < 40. Overrides need a reason and are audited.")

with tab_rules:
    show_rules(filtered, SCORING_WEIGHTS)

with tab_reports:
    show_reports(filtered)

with tab_intake:
    show_intake(chosen_lists, chosen_channels)

with tab_allocation:
    show_allocation(cases, filtered)
