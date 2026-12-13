"""The Rules tab: a quick guide for the registry team, with a score calculator."""

import pandas as pd
import streamlit as st

PENDING = ["Awaiting triage", "Needs more info"]

# priority, lowest score that earns it, score range as text
PRIORITIES = [
    ("P1 Urgent", 80, "Score 80 or more"),
    ("P2", 60, "Score 60 to 79"),
    ("P3", 40, "Score 40 to 59"),
    ("P4", 0, "Score under 40"),
]

ROUTES = [
    ("Urgent tenancy matter (P1)", "Urgent hearing list"),
    ("Urgent or vulnerable guardianship matter", "Duty member"),
    ("Complex civil matter", "Senior member, directions"),
    ("Bond matter with all documents", "Short hearing list"),
    ("Planning matter", "Compulsory conference"),
    ("Documents missing (and not urgent)", "Request info"),
    ("Low priority (P4)", "Mediation (ADR)"),
]

QUEUES = [
    ("Awaiting triage", "Not yet triaged"),
    ("Urgent (P1)", "Pending cases with priority P1"),
    ("Vulnerability flagged", "Pending cases flagged Safety, Interpreter or Capacity"),
    ("SLA at risk", "Pending cases due within 48 hours"),
    ("Needs more info", "Waiting on missing documents or details"),
    ("Triaged today", "Triage completed today"),
    ("All pending", "Awaiting triage and Needs more info together"),
]


def priority_for(score):
    return next(name for name, lowest, _ in PRIORITIES if score >= lowest)


def show_table(rows, headings):
    st.dataframe(pd.DataFrame(rows, columns=headings), hide_index=True, height="content")


def show_rules(cases, weights):
    st.header("Rules")
    st.caption("How cases are prioritised and where they go. A person always makes the final decision.")

    st.subheader("Priority levels")
    pending = cases[cases["queue_status"].isin(PENDING)]
    for column, (name, _, score_range) in zip(st.columns(4), PRIORITIES):
        count = int((pending["priority"] == name[:2]).sum())
        with column.container(border=True, key=f"panel_rule_{name[:2]}"):
            st.metric(name, f"{count} pending")
            st.caption(score_range)

    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(border=True, key="panel_calculator"):
            st.subheader("Score calculator")
            st.caption("Slide each factor to check what priority a case should get. Nothing is saved.")
            score = sum(st.slider(factor, 0, maximum, 0) for factor, maximum in weights.items())
            st.metric("Result", f"{score} out of 100: {priority_for(score)}")

    with right:
        with st.container(border=True, key="panel_routes"):
            st.subheader("Where should a case go?")
            show_table(ROUTES, ["If the case is...", "Suggested route"])
            st.caption("Changing a suggested route or priority needs a reason, and is audited.")

    with st.expander("What does each queue mean?"):
        show_table(QUEUES, ["Queue", "What's in it"])
