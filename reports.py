"""The Reports tab: simple summaries of the cases. Reads the data, never changes it."""

import pandas as pd
import streamlit as st

PENDING = ["Awaiting triage", "Needs more info"]
PRIORITIES = {"P1": "P1 Urgent", "P2": "P2", "P3": "P3", "P4": "P4"}
SLA_GROUPS = ["Due today or tomorrow", "Due in 2-7 days", "Due in 8+ days"]


def sla_group(text):
    """Turn 'Today', 'Tomorrow' or '6 days' into one of the SLA groups."""
    days = {"Today": 0, "Tomorrow": 1}.get(text)
    if days is None:
        days = int(text.split()[0])
    if days <= 1:
        return SLA_GROUPS[0]
    return SLA_GROUPS[1] if days <= 7 else SLA_GROUPS[2]


def bar_report(title, counts):
    """A heading and a sideways bar chart, kept in the order given."""
    with st.container(border=True):
        st.subheader(title)
        data = pd.DataFrame({"Group": counts.index, "Cases": counts.values})
        st.bar_chart(data, x="Group", y="Cases", x_label="Cases", y_label="", horizontal=True, sort=False)


def show_reports(cases):
    st.header("Reports")
    st.caption("Follows the case list and 'Lodged via' ticks on the left. Sample data.")

    pending = cases[cases["queue_status"].isin(PENDING)]
    if pending.empty:
        st.info("No pending cases to report on. Tick more boxes on the left.")
        return

    cards = st.columns(4)
    cards[0].metric("Pending cases", len(pending), border=True)
    cards[1].metric("Urgent (P1)", int((pending["priority"] == "P1").sum()), border=True)
    cards[2].metric("Average triage score", f"{pending['triage_score'].mean():.0f}", border=True)
    cards[3].metric("Total claimed (AUD)", f"{pending['claim_amount_aud'].sum():,.0f}", border=True)

    left, right = st.columns(2)
    with left:
        bar_report("Pending cases by case list", pending["case_list"].value_counts())
        bar_report(
            "Pending cases by SLA due date",
            pending["sla_due"].map(sla_group).value_counts().reindex(SLA_GROUPS, fill_value=0),
        )
    with right:
        bar_report(
            "Pending cases by priority",
            pending["priority"].value_counts().reindex(list(PRIORITIES), fill_value=0).rename(PRIORITIES),
        )
        bar_report("Pending cases by how they were lodged", pending["lodged_via"].value_counts())

    st.subheader("Summary by case list")
    summary = (
        pending.assign(
            urgent=pending["priority"] == "P1",
            needs_info=pending["queue_status"] == "Needs more info",
        )
        .groupby("case_list")
        .agg(
            Pending=("case_id", "count"),
            Urgent=("urgent", "sum"),
            Needs_info=("needs_info", "sum"),
            Average_score=("triage_score", "mean"),
            Claimed=("claim_amount_aud", "sum"),
        )
        .sort_values("Pending", ascending=False)
        .round({"Average_score": 0})
        .reset_index()
        .rename(
            columns={
                "case_list": "Case list",
                "Urgent": "Urgent (P1)",
                "Needs_info": "Needs more info",
                "Average_score": "Average score",
                "Claimed": "Total claimed (AUD)",
            }
        )
    )
    st.dataframe(
        summary,
        hide_index=True,
        column_config={
            "Average score": st.column_config.NumberColumn(format="%.0f"),
            "Total claimed (AUD)": st.column_config.NumberColumn(format="%.2f"),
        },
    )
    st.download_button(
        "Download summary (CSV)",
        summary.to_csv(index=False),
        file_name="case_summary.csv",
        mime="text/csv",
    )
