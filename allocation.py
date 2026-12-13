"""Who is looking after each case. Reads the CSV files and never changes them."""

from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"
PENDING = ["Awaiting triage", "Needs more info"]
MEDIATION_LIST = "Mediation (All Lists)"
TEAM_NAMES = {
    "Residential tenancies": "Tenancies team",
    "Civil claims": "Civil team",
    "Guardianship": "Guardianship team",
    "Planning & environment": "Planning team",
    MEDIATION_LIST: "Mediation team",
}


def load_staff():
    return pd.read_csv(DATA / "registry_staff.csv")


def load_intake():
    return pd.read_csv(DATA / "intake_log.csv")


def team_capacity(staff):
    """How full each team is, as a percentage."""
    totals = staff.groupby("assigned_list", sort=False)[["active_cases", "weekly_capacity"]].sum()
    percent = (100 * totals["active_cases"] / totals["weekly_capacity"]).round().astype(int)
    return {TEAM_NAMES.get(name, name): value for name, value in percent.items()}


def match_intake(cases, intake):
    """Link intake records to cases. Returns {case number: intake record}.

    The intake log has no case number, so a record matches a case with the same
    case list, lodgement method and claim amount. The closest date wins.
    """
    matches = {}
    for _, record in intake.iterrows():
        same = cases[
            (cases["case_list"] == record["case_list"])
            & (cases["lodged_via"] == record["lodged_via"])
            & (cases["claim_amount_aud"] == record["claim_amount_aud"])
            & ~cases["case_id"].isin(matches)
        ]
        if same.empty:
            continue
        received = pd.to_datetime(record["received_date"], format="%m-%d-%Y")
        gap = (pd.to_datetime(same["submitted_date"], format="%m-%d-%Y") - received).abs()
        matches[same.loc[gap.idxmin(), "case_id"]] = record
    return matches


def allocate(cases, intake, staff):
    """One row per pending case: the officer on file, or a suggested one."""
    matches = match_intake(cases, intake)
    spare = dict(zip(staff["officer_name"], staff["weekly_capacity"] - staff["active_cases"]))
    pending = cases[cases["queue_status"].isin(PENDING)].sort_values(
        ["priority", "triage_score"], ascending=[True, False]
    )

    rows = []
    for _, case in pending.iterrows():
        if case["case_id"] in matches:
            officer = matches[case["case_id"]]["assigned_officer"]
            how = "Assigned at intake"
        else:
            team = MEDIATION_LIST if case["suggested_route"] == "Mediation (ADR)" else case["case_list"]
            names = staff.loc[staff["assigned_list"] == team, "officer_name"]
            free = [name for name in names if spare[name] > 0]
            if free:
                officer = max(free, key=spare.get)  # whoever has the most room
                spare[officer] -= 1
                how = "Suggested"
            else:
                officer = "No one has room"
                how = "Needs a decision"
        rows.append(
            {
                "case_id": case["case_id"],
                "Priority": "P1 Urgent" if case["priority"] == "P1" else case["priority"],
                "Case no.": case["case_id"],
                "Matter": case["matter_title"],
                "List": case["case_list"],
                "SLA due": case["sla_due"],
                "Officer": officer,
                "How": how,
            }
        )
    return pd.DataFrame(rows)


def show_allocation(all_cases, shown_cases):
    st.header("Allocation")
    st.caption(
        "Officers come from the intake log. Where there is no intake record, the officer in "
        "that team with the most room is suggested. A person makes the decision. Sample data."
    )

    staff = load_staff()
    table = allocate(all_cases, load_intake(), staff)
    table = table[table["case_id"].isin(shown_cases["case_id"])].drop(columns="case_id")

    st.subheader(f"Pending cases: {len(table)}")
    if table.empty:
        st.info("No pending cases to show. Tick more boxes on the left.")
    else:
        st.dataframe(table, hide_index=True, height="content")
        st.download_button(
            "Download allocations (CSV)",
            table.to_csv(index=False),
            file_name="case_allocations.csv",
            mime="text/csv",
        )

    st.subheader("Staff workload")
    suggested = table.loc[table["How"] == "Suggested", "Officer"].value_counts() if not table.empty else {}
    extra = staff["officer_name"].map(lambda name: int(suggested.get(name, 0)))
    workload = pd.DataFrame(
        {
            "Officer": staff["officer_name"],
            "Role": staff["role_title"],
            "List": staff["assigned_list"],
            "Active cases": staff["active_cases"],
            "Capacity": staff["weekly_capacity"],
            "Suggested extra": extra,
            "Room left": staff["weekly_capacity"] - staff["active_cases"] - extra,
            "Specialties": staff["specialties"].str.replace(";", ", "),
        }
    )
    st.dataframe(workload, hide_index=True, height="content")


def show_intake(shown_lists, shown_channels):
    st.header("Intake")
    st.caption("Applications received, from the intake log. Sample data.")
    intake = load_intake()
    intake = intake[intake["case_list"].isin(shown_lists) & intake["lodged_via"].isin(shown_channels)]
    if intake.empty:
        st.info("No intake records to show. Tick more boxes on the left.")
        return
    table = intake.assign(docs_complete=intake["docs_complete"].map({True: "Yes", False: "No"}))
    table.columns = [
        "Intake no.", "Received", "Applicant", "Respondent", "List",
        "Lodged via", "Claim (AUD)", "Documents complete", "Officer", "Status",
    ]
    st.dataframe(table, hide_index=True, height="content")
