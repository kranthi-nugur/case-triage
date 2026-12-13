"""The look of the portal: the top banner, the logo and some styling."""

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"

STYLE = """
<style>
.block-container { padding-top: 3.5rem; }
header[data-testid="stHeader"] { background: transparent; }

.banner {
    display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
    padding: 18px 24px; border-radius: 14px;
    background: linear-gradient(110deg, #0f172a 0%, #172554 65%, #1e3a8a 100%);
    border-bottom: 4px solid #d97757;
    color: #ffffff;
}
.banner img { height: 46px; width: auto; }
.banner .title {
    font-size: 1.6rem; font-weight: 700; line-height: 1.2;
    padding-left: 18px; border-left: 1px solid rgba(255, 255, 255, 0.35);
}
.banner .user {
    margin-left: auto; padding: 6px 14px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.12); font-size: 0.9rem;
}

[data-testid="stMetric"] { background: #ffffff; }
.st-key-panel_capacity, .st-key-panel_weights, .st-key-panel_case,
.st-key-panel_calculator, .st-key-panel_routes,
[class*="st-key-panel_rule_"] { background: #ffffff; }
.st-key-panel_rule_P1 [data-testid="stMetricValue"] { color: #b42318; }
.st-key-panel_capacity h3, .st-key-panel_weights h3 { font-size: 1.1rem; }
.st-key-card_urgent [data-testid="stMetricValue"] { color: #b42318; }
.st-key-card_sla [data-testid="stMetricValue"] { color: #b45309; }
</style>
"""


def logo_source():
    """The company logo, packed into text so the banner can display it."""
    logo = ASSETS / "logo" / "CloudTransformlogo.png"
    return f"data:image/png;base64,{base64.b64encode(logo.read_bytes()).decode()}"


def show_banner():
    st.html(STYLE)
    st.html(
        f"""
        <div class="banner">
            <img src="{logo_source()}" alt="Cloud Transform logo">
            <div class="title">Casework · Triage</div>
            <div class="user">Registry team</div>
        </div>
        """
    )
