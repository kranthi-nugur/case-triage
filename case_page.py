"""The page that shows one case on its own."""

import streamlit as st


def show_case_page(cases, case_id):
    if st.button("← Back to triage queue"):
        st.query_params.clear()
        st.rerun()

    match = cases[cases["case_id"] == case_id]
    if match.empty:
        st.error("That case number wasn't found.")
        return
    case = match.iloc[0]

    st.header(f"{case['case_id']}: {case['matter_title']}")
    st.caption(f"{case['case_list']} · Lodged {case['submitted_date']} via {case['lodged_via']}")

    priority = case["priority"] + (" Urgent" if case["priority"] == "P1" else "")
    cards = st.columns(4)
    cards[0].metric("Priority", priority, border=True)
    cards[1].metric("Triage score", int(case["triage_score"]), border=True)
    cards[2].metric("SLA due", case["sla_due"], border=True)
    cards[3].metric("Claim (AUD)", f"{case['claim_amount_aud']:,.2f}", border=True)

    with st.container(border=True, key="panel_case"):
        st.write(f"**Status:** {case['queue_status']}")
        st.write(f"**Flags:** {case['flags'].replace(';', ', ')}")
        st.write(f"**Suggested route:** {case['suggested_route']} (a person makes the decision)")
        st.write("**Application**")
        st.text(case["raw_application_text"])
        st.write("**Attached documents**")
        for document in case["attached_docs"].split(";"):
            st.text(document)
