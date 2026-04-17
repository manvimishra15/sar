import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import streamlit.components.v1 as st_components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import joblib
import numpy as np
from datetime import datetime
import json
import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from utils.report_generator import generate_sar_report, generate_dynamic_reasons, generate_recommendation, build_sar_pdf
from engine.care_model import analyze_context, multi_signal_decision, infer_intent, classify_typology
from audit.audit_log import log_decision, log_human_edit, log_approval, get_case_trail

FEATURES = [
    "amount", "foreign_txn", "crypto_ratio", "salary", "txn_freq",
    "salary_vs_amount", "foreign_ratio", "high_amount_flag", "crypto_flag",
    "velocity_score", "layering_score", "round_amount", "smurfing_score",
    "offshore_score", "behavior_deviation", "is_night", "night_ratio",
    "is_weekend", "burst_score", "same_amount_ratio", "new_country_flag",
    "rolling_24h_amount", "velocity_amount_ratio", "unique_hours", "time_diversity",
    "time_ts", "user_avg_amount", "historical_max", "beyond_historical",
    "occupation_Business", "occupation_Employee", "occupation_Freelancer",
    "channel_Card", "channel_Crypto", "channel_UPI", "channel_Wire",
    "country_India", "country_Singapore", "country_UAE", "country_UK", "country_USA",
    "counterparty_Family", "counterparty_Hospital", "counterparty_Merchant",
    "counterparty_Shell", "counterparty_Unknown", "counterparty_Wallet",
]

@st.cache_resource
def load_model():
    model_path = os.path.join(os.path.dirname(__file__), "modeltrain", "fraud_model.pkl")
    scaler_path = os.path.join(os.path.dirname(__file__), "modeltrain", "scaler.pkl")
    return joblib.load(model_path), joblib.load(scaler_path)

model, scaler = load_model()

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="SentinelAI — AML Compliance",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# DYNAMIC CSS — Light + Dark mode
# ============================================================

def get_css(dark: bool) -> str:
    if dark:
        vars_block = """
    --bg:        #0F1117;
    --card-bg:   #1A1F2E;
    --card-bg2:  #1F2537;
    --border:    #2A3040;
    --border2:   #323A50;
    --text:      #E8EDF5;
    --muted:     #7A8899;
    --navy:      #0D1421;
    --accent:    #3B9EFF;
    --secondary: #2DD4BF;
    --premium:   #D4B97A;
    --risk-high: #F87171;
    --risk-med:  #FBB040;
    --risk-low:  #4ADE80;
    --shadow:    rgba(0,0,0,0.4);
    --hover:     rgba(255,255,255,0.03);
    --glow-accent: rgba(59,158,255,0.15);
    --sidebar-bg: linear-gradient(180deg, #0D1421 0%, #111827 100%);
    --sidebar-text: #C8D3E0;
    --card-shadow: 0 4px 24px rgba(0,0,0,0.3);
    --radius: 14px;
"""
        body_bg = "#0F1117"
        h_color = "#E8EDF5"
    else:
        vars_block = """
    --bg:        #F4F6FA;
    --card-bg:   #FFFFFF;
    --card-bg2:  #F9FAFB;
    --border:    #E2E8F0;
    --border2:   #CBD5E1;
    --text:      #0F172A;
    --muted:     #64748B;
    --navy:      #0A2540;
    --accent:    #2563EB;
    --secondary: #0D9488;
    --premium:   #B8973E;
    --risk-high: #DC2626;
    --risk-med:  #D97706;
    --risk-low:  #16A34A;
    --shadow:    rgba(0,0,0,0.06);
    --hover:     rgba(0,0,0,0.02);
    --glow-accent: rgba(37,99,235,0.08);
    --sidebar-bg: linear-gradient(180deg, #0A2540 0%, #0F3460 100%);
    --sidebar-text: #CBD5E1;
    --card-shadow: 0 2px 12px rgba(0,0,0,0.06);
    --radius: 14px;
"""
        body_bg = "#F4F6FA"
        h_color = "#0A2540"

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Sora:wght@400;600;700;800&display=swap');

:root {{ {vars_block} }}

/* ── Global ── */
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    background-color: {body_bg} !important;
    font-family: 'Inter', sans-serif !important;
    color: var(--text) !important;
}}
[data-testid="stHeader"] {{ background: transparent !important; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 2rem !important; }}

/* ── Sidebar ── */
[data-testid="stSidebar"] {{
    background: var(--sidebar-bg) !important;
    border-right: 1px solid var(--border) !important;
}}
[data-testid="stSidebar"] * {{
    color: var(--sidebar-text) !important;
    font-family: 'Inter', sans-serif !important;
}}
[data-testid="stSidebar"] hr {{
    border-color: rgba(255,255,255,0.08) !important;
    margin: 10px 0 !important;
}}
[data-testid="stSidebar"] .stButton > button {{
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    color: var(--sidebar-text) !important;
    text-align: left !important;
    justify-content: flex-start !important;
    transition: all 0.18s ease !important;
    border-radius: 10px !important;
    padding: 9px 14px !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.01em !important;
    width: 100% !important;
    margin-bottom: 4px !important;
}}
[data-testid="stSidebar"] .stButton > button:hover {{
    background: rgba(59,158,255,0.12) !important;
    border-color: rgba(59,158,255,0.3) !important;
    color: #fff !important;
    transform: translateX(3px) !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: rgba(59,158,255,0.18) !important;
    border-color: rgba(59,158,255,0.4) !important;
    color: #fff !important;
}}

/* ── Headings ── */
h1, h2, h3 {{
    font-family: 'Sora', sans-serif !important;
    color: {h_color} !important;
    letter-spacing: -0.02em !important;
}}
h1 {{ font-size: 2rem !important; font-weight: 800 !important; }}
h2 {{ font-size: 1.4rem !important; font-weight: 700 !important; }}
h3 {{ font-size: 1.1rem !important; font-weight: 600 !important; }}

/* ── Cards ── */
.card {{
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 22px 24px;
    margin-bottom: 14px;
    box-shadow: var(--card-shadow);
    transition: box-shadow 0.2s, transform 0.2s;
}}
.card:hover {{ box-shadow: 0 6px 28px var(--shadow); }}
.card-header {{
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    letter-spacing: -0.01em;
}}

/* ── Metric cards ── */
.metric-card {{
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 22px;
    box-shadow: var(--card-shadow);
    transition: all 0.2s;
    position: relative;
    overflow: hidden;
}}
.metric-card::after {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--accent), var(--secondary));
    opacity: 0;
    transition: opacity 0.2s;
}}
.metric-card:hover::after {{ opacity: 1; }}
.metric-value {{
    font-family: 'Sora', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: var(--text);
    line-height: 1.1;
}}
.metric-label {{
    font-size: 0.75rem;
    color: var(--muted);
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
}}
.metric-delta {{
    font-size: 0.75rem;
    margin-top: 4px;
}}

/* ── Risk border accents ── */
.risk-border-high   {{ border-left: 3px solid var(--risk-high) !important; }}
.risk-border-medium {{ border-left: 3px solid var(--risk-med)  !important; }}
.risk-border-low    {{ border-left: 3px solid var(--risk-low)  !important; }}
.risk-border-accent {{ border-left: 3px solid var(--accent)    !important; }}

/* ── Badges ── */
.badge {{
    display: inline-flex;
    align-items: center;
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    border: 1px solid transparent;
}}
.badge-high, .badge-critical {{
    background: rgba(220,38,38,0.12);
    color: var(--risk-high);
    border-color: rgba(220,38,38,0.25);
}}
.badge-medium {{
    background: rgba(217,119,6,0.12);
    color: var(--risk-med);
    border-color: rgba(217,119,6,0.25);
}}
.badge-low {{
    background: rgba(22,163,74,0.12);
    color: var(--risk-low);
    border-color: rgba(22,163,74,0.25);
}}
.badge-status {{
    background: var(--glow-accent);
    color: var(--accent);
    border-color: rgba(59,158,255,0.25);
}}
.badge-tag {{
    background: rgba(13,148,136,0.1);
    color: var(--secondary);
    border-color: rgba(13,148,136,0.2);
}}

/* ── Tables ── */
.styled-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85rem;
}}
.styled-table th {{
    text-align: left;
    padding: 11px 16px;
    background: var(--card-bg2);
    border-bottom: 1px solid var(--border);
    color: var(--muted);
    font-weight: 700;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.07em;
}}
.styled-table td {{
    padding: 11px 16px;
    border-bottom: 1px solid var(--border);
    color: var(--text);
}}
.styled-table tr:hover td {{
    background: var(--hover);
}}
.flag-cell {{
    background: rgba(220,38,38,0.08);
    color: var(--risk-high);
    font-size: 0.72rem;
    border-radius: 6px;
    padding: 3px 8px;
    font-weight: 600;
}}
.link-cell {{ color: var(--accent); font-weight: 600; cursor: pointer; }}

/* ── Insight cards ── */
.insight-high    {{ background: rgba(220,38,38,0.06);  border: 1px solid rgba(220,38,38,0.15);  border-radius: var(--radius); padding: 14px; margin-bottom: 10px; border-left: 3px solid var(--risk-high) !important; }}
.insight-medium  {{ background: rgba(217,119,6,0.06);  border: 1px solid rgba(217,119,6,0.15);  border-radius: var(--radius); padding: 14px; margin-bottom: 10px; border-left: 3px solid var(--risk-med) !important; }}
.insight-accent  {{ background: var(--glow-accent);     border: 1px solid rgba(59,158,255,0.15); border-radius: var(--radius); padding: 14px; margin-bottom: 10px; border-left: 3px solid var(--accent) !important; }}
.insight-premium {{ background: rgba(184,151,62,0.06); border: 1px solid rgba(184,151,62,0.15); border-radius: var(--radius); padding: 14px; border-left: 3px solid var(--premium) !important; }}

/* ── Confidence bars ── */
.conf-bar-track {{
    height: 5px;
    background: var(--border);
    border-radius: 99px;
    overflow: hidden;
    margin-top: 7px;
}}
.conf-bar-fill {{
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, var(--accent), var(--secondary));
    transition: width 0.6s ease;
}}

/* ── Timeline ── */
.timeline-line {{
    position: relative;
    padding-left: 28px;
    margin-left: 10px;
    border-left: 2px solid var(--border);
}}
.timeline-entry {{ position: relative; padding-bottom: 18px; }}
.timeline-dot {{
    position: absolute;
    left: -37px; top: 3px;
    width: 13px; height: 13px;
    border-radius: 50%;
    border: 2px solid;
}}
.timeline-dot-ai    {{ border-color: var(--accent);  background: var(--glow-accent); }}
.timeline-dot-human {{ border-color: var(--premium); background: rgba(184,151,62,0.15); }}

/* ── Diff ── */
.diff-ai    {{ background: rgba(220,38,38,0.05);  border: 1px solid rgba(220,38,38,0.2);  border-radius: var(--radius); padding: 14px; }}
.diff-human {{ background: rgba(22,163,74,0.05);  border: 1px solid rgba(22,163,74,0.2);  border-radius: var(--radius); padding: 14px; }}

/* ── Buttons ── */
.stButton > button {{
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    padding: 9px 20px !important;
    transition: all 0.18s ease !important;
    letter-spacing: 0.01em !important;
}}
.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, var(--accent), #6366F1) !important;
    border: none !important;
    color: #fff !important;
    box-shadow: 0 4px 14px rgba(59,158,255,0.3) !important;
}}
.stButton > button[kind="primary"]:hover {{
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(59,158,255,0.4) !important;
}}
.stButton > button[kind="secondary"] {{
    background: var(--card-bg) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
}}
.stButton > button[kind="secondary"]:hover {{
    background: var(--hover) !important;
    border-color: var(--accent) !important;
}}

/* ── Download button ── */
.stDownloadButton > button {{
    background: linear-gradient(135deg, #16A34A, #0D9488) !important;
    border: none !important;
    color: #fff !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 14px rgba(22,163,74,0.3) !important;
    transition: all 0.18s ease !important;
}}
.stDownloadButton > button:hover {{
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(22,163,74,0.4) !important;
}}

/* ── Inputs ── */
.stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {{
    background: var(--card-bg) !important;
    border: 1px solid var(--border) !important;
    border-radius: 9px !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.15s !important;
}}
.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--glow-accent) !important;
}}
label, .stSelectbox label, .stNumberInput label, .stSlider label,
.stCheckbox label, .stTextInput label, .stTextArea label {{
    color: var(--text) !important;
    font-size: 0.825rem !important;
    font-weight: 600 !important;
}}

/* ── Sliders ── */
.stSlider [data-baseweb="slider"] div[role="slider"] {{
    background: var(--accent) !important;
    border-color: var(--accent) !important;
}}

/* ── Expander ── */
.streamlit-expanderHeader {{
    background: var(--card-bg2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
}}
.streamlit-expanderContent {{
    background: var(--card-bg) !important;
    border: 1px solid var(--border) !important;
    border-top: none !important;
    border-radius: 0 0 10px 10px !important;
}}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{
    background: var(--card-bg2) !important;
    border-radius: 10px !important;
    padding: 4px !important;
    gap: 4px !important;
    border: 1px solid var(--border) !important;
}}
.stTabs [data-baseweb="tab"] {{
    border-radius: 8px !important;
    color: var(--muted) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 7px 16px !important;
    background: transparent !important;
}}
.stTabs [aria-selected="true"] {{
    background: var(--accent) !important;
    color: #fff !important;
}}

/* ── Misc ── */
.subtitle {{
    color: var(--muted);
    font-size: 0.9rem;
    margin-top: -6px;
    margin-bottom: 28px;
    line-height: 1.5;
}}
.section-gap {{ margin-bottom: 28px; }}
.stSpinner > div {{ border-top-color: var(--accent) !important; }}
[data-testid="stAlert"] {{
    border-radius: 10px !important;
    border: 1px solid var(--border) !important;
}}

/* ── Scrollbar ── */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: var(--border2); border-radius: 99px; }}
::-webkit-scrollbar-thumb:hover {{ background: var(--muted); }}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, [data-testid="stToolbar"] {{ visibility: hidden; }}
</style>
"""

# ── Dark mode state ───────────────────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

st.markdown(get_css(st.session_state.dark_mode), unsafe_allow_html=True)

# ============================================================
# MOCK DATA
# ============================================================

CASES = [
    {"id": "c1", "caseNumber": "SAR-2024-001", "customerName": "Meridian Holdings LLC", "customerId": "CUS-88421", "status": "under_review", "riskLevel": "high", "assignedTo": "Sarah Chen", "createdAt": "2024-01-15", "updatedAt": "2024-01-18", "type": "Structuring", "totalAmount": 847500, "transactionCount": 34, "summary": "Multiple cash deposits just below $10,000 threshold across 5 branches over 3 weeks."},
    {"id": "c2", "caseNumber": "SAR-2024-002", "customerName": "Atlas Import-Export Co", "customerId": "CUS-76215", "status": "open", "riskLevel": "high", "assignedTo": "Michael Torres", "createdAt": "2024-01-20", "updatedAt": "2024-01-22", "type": "Layering", "totalAmount": 2340000, "transactionCount": 18, "summary": "Complex wire transfer patterns through multiple shell companies in high-risk jurisdictions."},
    {"id": "c3", "caseNumber": "SAR-2024-003", "customerName": "James Whitmore", "customerId": "CUS-93102", "status": "escalated", "riskLevel": "medium", "assignedTo": "Lisa Park", "createdAt": "2024-02-01", "updatedAt": "2024-02-05", "type": "Unusual Activity", "totalAmount": 125000, "transactionCount": 8, "summary": "Sudden high-value transactions inconsistent with customer profile and stated income."},
    {"id": "c4", "caseNumber": "SAR-2024-004", "customerName": "Pinnacle Ventures Inc", "customerId": "CUS-61884", "status": "open", "riskLevel": "medium", "assignedTo": "David Kim", "createdAt": "2024-02-10", "updatedAt": "2024-02-12", "type": "Rapid Movement", "totalAmount": 560000, "transactionCount": 22, "summary": "Funds received and transferred out within 24 hours across multiple accounts."},
    {"id": "c5", "caseNumber": "SAR-2024-005", "customerName": "Elena Rodriguez", "customerId": "CUS-44219", "status": "closed", "riskLevel": "low", "assignedTo": "Sarah Chen", "createdAt": "2024-02-15", "updatedAt": "2024-02-20", "type": "Third-Party Transfers", "totalAmount": 45000, "transactionCount": 6, "summary": "Multiple third-party transfers to unrelated individuals. Cleared after review."},
    {"id": "c6", "caseNumber": "SAR-2024-006", "customerName": "Oceanic Trading Group", "customerId": "CUS-55723", "status": "under_review", "riskLevel": "high", "assignedTo": "Michael Torres", "createdAt": "2024-03-01", "updatedAt": "2024-03-04", "type": "Trade-Based Laundering", "totalAmount": 4200000, "transactionCount": 45, "summary": "Overvalued invoices for commodity imports with discrepancies in shipping records."},
]

TRANSACTIONS = [
    {"id": "t1", "caseId": "c1", "date": "2024-01-03", "type": "Cash Deposit", "amount": 9800, "from": "Cash", "to": "ACC-8842-01", "desc": "Branch deposit - Downtown", "flag": True, "reason": "Just below CTR threshold"},
    {"id": "t2", "caseId": "c1", "date": "2024-01-04", "type": "Cash Deposit", "amount": 9500, "from": "Cash", "to": "ACC-8842-01", "desc": "Branch deposit - Midtown", "flag": True, "reason": "Just below CTR threshold"},
    {"id": "t3", "caseId": "c1", "date": "2024-01-05", "type": "Cash Deposit", "amount": 9900, "from": "Cash", "to": "ACC-8842-02", "desc": "Branch deposit - Westside", "flag": True, "reason": "Just below CTR threshold"},
    {"id": "t4", "caseId": "c1", "date": "2024-01-08", "type": "Wire Transfer", "amount": 28000, "from": "ACC-8842-01", "to": "EXT-771204", "desc": "Wire to offshore account", "flag": True, "reason": "High-risk jurisdiction"},
    {"id": "t5", "caseId": "c1", "date": "2024-01-10", "type": "Cash Deposit", "amount": 9700, "from": "Cash", "to": "ACC-8842-03", "desc": "Branch deposit - East End", "flag": True, "reason": "Pattern detected"},
    {"id": "t6", "caseId": "c2", "date": "2024-01-18", "type": "Wire Transfer", "amount": 500000, "from": "ACC-7621-01", "to": "SHELL-001", "desc": "Transfer to Bahamas entity", "flag": True, "reason": "Shell company"},
    {"id": "t7", "caseId": "c2", "date": "2024-01-19", "type": "Wire Transfer", "amount": 500000, "from": "SHELL-001", "to": "SHELL-002", "desc": "Inter-company transfer", "flag": True, "reason": "Layering pattern"},
    {"id": "t8", "caseId": "c2", "date": "2024-01-20", "type": "Wire Transfer", "amount": 490000, "from": "SHELL-002", "to": "ACC-FINAL", "desc": "Final destination account", "flag": True, "reason": "Rapid movement"},
    {"id": "t9", "caseId": "c3", "date": "2024-01-28", "type": "Wire Transfer", "amount": 75000, "from": "EXT-UNKNOWN", "to": "ACC-9310-01", "desc": "Incoming international wire", "flag": True, "reason": "Inconsistent with profile"},
    {"id": "t10", "caseId": "c3", "date": "2024-01-30", "type": "Check Deposit", "amount": 50000, "from": "Third Party", "to": "ACC-9310-01", "desc": "Third-party check", "flag": False, "reason": ""},
]

ALERTS = [
    {"id": "a1", "caseId": "c1", "severity": "critical", "type": "Structuring", "description": "34 cash deposits below $10,000 CTR threshold detected across multiple branches", "createdAt": "2024-01-15", "status": "acknowledged", "tags": ["structuring", "cash", "multi-branch"]},
    {"id": "a2", "caseId": "c2", "severity": "critical", "type": "Layering", "description": "Complex wire transfer chain through 3 shell companies in Bahamas and Cayman Islands", "createdAt": "2024-01-20", "status": "new", "tags": ["layering", "shell-company", "offshore"]},
    {"id": "a3", "caseId": "c3", "severity": "high", "type": "Unusual Activity", "description": "Wire transfer 5x larger than historical average for this customer profile", "createdAt": "2024-02-01", "status": "acknowledged", "tags": ["unusual-activity", "profile-mismatch"]},
    {"id": "a4", "caseId": "c4", "severity": "high", "type": "Rapid Movement", "description": "Funds deposited and withdrawn within 24 hours across 4 accounts", "createdAt": "2024-02-10", "status": "new", "tags": ["rapid-movement", "multi-account"]},
    {"id": "a5", "caseId": "c6", "severity": "critical", "type": "Trade-Based Laundering", "description": "Invoice amounts exceed fair market value by 300% for declared commodities", "createdAt": "2024-03-01", "status": "new", "tags": ["trade-based", "over-invoicing", "commodities"]},
    {"id": "a6", "caseId": "c1", "severity": "medium", "type": "Velocity", "description": "Deposit frequency increased 400% compared to prior 6-month average", "createdAt": "2024-01-16", "status": "resolved", "tags": ["velocity", "pattern-change"]},
    {"id": "a7", "caseId": "c5", "severity": "low", "type": "Third-Party", "description": "Multiple transfers to unrelated individuals not previously seen", "createdAt": "2024-02-15", "status": "resolved", "tags": ["third-party", "new-recipients"]},
]

REPORTS = [
    {
        "id": "r1", "caseId": "c1", "caseNumber": "SAR-2024-001", "customerName": "Meridian Holdings LLC",
        "status": "review", "riskScore": 92, "createdAt": "2024-01-18", "updatedAt": "2024-01-19",
        "narrative": {
            "introduction": "This Suspicious Activity Report is filed regarding Meridian Holdings LLC (Customer ID: CUS-88421), a Delaware-registered limited liability company that has maintained accounts with the institution since March 2022. The activity described herein occurred between January 3, 2024 and January 15, 2024.",
            "customerProfile": "Meridian Holdings LLC is registered as a consulting firm with stated annual revenue of $500,000. The company's beneficial owner is Robert J. Caldwell, who opened the accounts citing domestic business operations. The customer maintains three checking accounts across multiple branches. Historical transaction patterns show average monthly deposits of $15,000-$20,000, primarily via ACH and check deposits.",
            "transactionAnalysis": "Between January 3 and January 15, 2024, 34 cash deposits totaling $847,500 were made across 5 branch locations. Individual deposit amounts ranged from $8,200 to $9,900, all falling below the $10,000 Currency Transaction Report (CTR) threshold. Deposits were made at different branches, often on consecutive business days. On January 8, a wire transfer of $28,000 was initiated to an account held at a financial institution in the Cayman Islands.",
            "suspiciousIndicators": "The following indicators of suspicious activity were identified: (1) Structured cash deposits deliberately kept below the $10,000 CTR reporting threshold; (2) Use of multiple branch locations to avoid detection; (3) Deposit amounts and frequency inconsistent with stated business type and historical patterns; (4) Subsequent wire transfer to a high-risk jurisdiction; (5) Total deposit volume represents a 4,200% increase over the prior 6-month average.",
            "conclusion": "Based on the analysis of transaction patterns, the deliberate structuring of deposits below the CTR threshold, and the subsequent movement of funds to a high-risk jurisdiction, this activity is being reported as suspicious. The institution recommends continued monitoring and potential account restrictions pending further investigation.",
        }
    },
    {
        "id": "r2", "caseId": "c2", "caseNumber": "SAR-2024-002", "customerName": "Atlas Import-Export Co",
        "status": "draft", "riskScore": 88, "createdAt": "2024-01-22", "updatedAt": "2024-01-22",
        "narrative": {
            "introduction": "This SAR pertains to Atlas Import-Export Co (CUS-76215), flagged for complex layering activity involving multiple shell entities across high-risk jurisdictions.",
            "customerProfile": "Atlas Import-Export Co is a Florida-registered corporation engaged in international trade. The company was established in 2021 with stated revenue of $3M annually.",
            "transactionAnalysis": "18 wire transfers totaling $2,340,000 were traced through a chain of three shell companies registered in the Bahamas and Cayman Islands.",
            "suspiciousIndicators": "Key indicators include: (1) Use of shell companies with no apparent business purpose; (2) Rapid fund movement through multiple jurisdictions; (3) Transaction amounts inconsistent with trade documentation.",
            "conclusion": "The layering pattern and use of offshore shell companies strongly suggest money laundering activity. Immediate escalation recommended.",
        }
    },
    {
        "id": "r3", "caseId": "c5", "caseNumber": "SAR-2024-005", "customerName": "Elena Rodriguez",
        "status": "filed", "riskScore": 35, "createdAt": "2024-02-18", "updatedAt": "2024-02-20", "filedBy": "Sarah Chen",
        "narrative": {
            "introduction": "This report documents the review of third-party transfer activity associated with Elena Rodriguez (CUS-44219).",
            "customerProfile": "Elena Rodriguez is an individual account holder since 2019 with a consistent financial profile.",
            "transactionAnalysis": "6 transfers totaling $45,000 were made to 4 different individuals over a 2-week period.",
            "suspiciousIndicators": "Initial flags included transfers to previously unseen recipients. Upon review, customer provided documentation showing these were related to a family real estate transaction.",
            "conclusion": "After review, the activity was determined to be consistent with the customer's explanation. Case closed with no further action required.",
        }
    },
]

AUDIT_TRACE = {
    "reportId": "r1", "caseId": "c1",
    "inputData": {"transactionCount": 34, "totalAmount": 847500, "dateRange": "Jan 3 - Jan 15, 2024", "rulesTriggered": ["Structuring Detection", "CTR Threshold Avoidance", "Multi-Branch Pattern", "Velocity Anomaly", "High-Risk Jurisdiction Transfer"]},
    "ruleDetection": [
        {"rule": "Structuring Detection", "confidence": 0.96, "evidence": "34 deposits below $10,000 threshold across 5 branches"},
        {"rule": "CTR Threshold Avoidance", "confidence": 0.94, "evidence": "All deposit amounts between $8,200 and $9,900"},
        {"rule": "Multi-Branch Pattern", "confidence": 0.91, "evidence": "5 different branch locations used within 12 days"},
        {"rule": "Velocity Anomaly", "confidence": 0.89, "evidence": "4,200% increase in deposit volume vs 6-month average"},
        {"rule": "High-Risk Jurisdiction", "confidence": 0.85, "evidence": "Wire transfer to Cayman Islands account"},
    ],
    "aiGeneration": {
        "prompt": "Generate a SAR narrative for case SAR-2024-001 involving Meridian Holdings LLC. The subject engaged in structured cash deposits below the $10,000 CTR threshold across multiple branches, followed by wire transfers to high-risk jurisdictions.",
        "context": "Customer: Meridian Holdings LLC (CUS-88421), Delaware LLC, consulting firm. Beneficial owner: Robert J. Caldwell. 3 checking accounts. Historical avg: $15-20K/month. Alert period: Jan 3-15, 2024. 34 cash deposits totaling $847,500. Wire transfer of $28,000 to Cayman Islands.",
        "output": "The AI-generated narrative covered all 5 sections with detailed transaction analysis and regulatory references.",
        "model": "SAR-Generator v2.1",
        "timestamp": "2024-01-18 14:00:00",
    },
    "sentenceExplainability": [
        {"sentence": "34 cash deposits totaling $847,500 were made across 5 branch locations.", "source": "Transaction Database", "confidence": 0.99, "dataPoints": ["Transaction count: 34", "Sum: $847,500", "Unique branches: 5"]},
        {"sentence": "Individual deposit amounts ranged from $8,200 to $9,900, all falling below the $10,000 CTR threshold.", "source": "Transaction Analysis Engine", "confidence": 0.98, "dataPoints": ["Min deposit: $8,200", "Max deposit: $9,900", "CTR threshold: $10,000"]},
        {"sentence": "Total deposit volume represents a 4,200% increase over the prior 6-month average.", "source": "Behavioral Analytics", "confidence": 0.95, "dataPoints": ["Current period: $847,500", "6-month avg: $20,000/month", "Increase: 4,200%"]},
        {"sentence": "A wire transfer of $28,000 was initiated to an account held at a financial institution in the Cayman Islands.", "source": "Wire Transfer Records", "confidence": 0.99, "dataPoints": ["Amount: $28,000", "Destination: Cayman Islands", "Date: Jan 8, 2024"]},
    ],
    "timeline": [
        {"timestamp": "2024-01-15 10:30", "action": "Alert Generated", "actor": "System", "actorType": "ai", "details": "Structuring detection rule triggered for Meridian Holdings LLC"},
        {"timestamp": "2024-01-15 11:00", "action": "Case Created", "actor": "System", "actorType": "ai", "details": "Case SAR-2024-001 auto-created from alert aggregation"},
        {"timestamp": "2024-01-15 14:30", "action": "Case Assigned", "actor": "Sarah Chen", "actorType": "human", "details": "Case assigned to Senior AML Analyst Sarah Chen"},
        {"timestamp": "2024-01-16 09:00", "action": "Review Started", "actor": "Sarah Chen", "actorType": "human", "details": "Manual review of transaction patterns initiated"},
        {"timestamp": "2024-01-17 15:00", "action": "Additional Data Requested", "actor": "Sarah Chen", "actorType": "human", "details": "Requested branch surveillance footage and teller notes"},
        {"timestamp": "2024-01-18 14:00", "action": "SAR Narrative Generated", "actor": "AI Engine", "actorType": "ai", "details": "AI-generated SAR narrative created using SAR-Generator v2.1"},
        {"timestamp": "2024-01-18 16:00", "action": "Narrative Edited", "actor": "Sarah Chen", "actorType": "human", "details": "Manual edits to conclusion section for regulatory precision"},
        {"timestamp": "2024-01-19 10:00", "action": "Submitted for Review", "actor": "Sarah Chen", "actorType": "human", "details": "SAR submitted to Compliance Officer for approval"},
    ],
    "humanEdits": [
        {
            "original": "Based on the analysis, this activity appears suspicious and warrants further investigation.",
            "edited": "Based on the analysis of transaction patterns, the deliberate structuring of deposits below the CTR threshold, and the subsequent movement of funds to a high-risk jurisdiction, this activity is being reported as suspicious.",
            "editor": "Sarah Chen",
            "timestamp": "2024-01-18 16:00",
        }
    ],
}

MONTHLY_RISK = [
    {"month": "Jul", "high": 12, "medium": 24, "low": 45},
    {"month": "Aug", "high": 15, "medium": 22, "low": 38},
    {"month": "Sep", "high": 18, "medium": 28, "low": 42},
    {"month": "Oct", "high": 14, "medium": 31, "low": 50},
    {"month": "Nov", "high": 20, "medium": 26, "low": 44},
    {"month": "Dec", "high": 22, "medium": 30, "low": 48},
    {"month": "Jan", "high": 25, "medium": 34, "low": 41},
    {"month": "Feb", "high": 19, "medium": 29, "low": 46},
    {"month": "Mar", "high": 28, "medium": 32, "low": 39},
]

CASE_VOLUME = [
    {"month": "Jul", "cases": 81, "sars": 12},
    {"month": "Aug", "cases": 75, "sars": 15},
    {"month": "Sep", "cases": 88, "sars": 18},
    {"month": "Oct", "cases": 95, "sars": 14},
    {"month": "Nov", "cases": 90, "sars": 20},
    {"month": "Dec", "cases": 100, "sars": 22},
    {"month": "Jan", "cases": 100, "sars": 25},
    {"month": "Feb", "cases": 94, "sars": 19},
    {"month": "Mar", "cases": 99, "sars": 28},
]

TYPOLOGY_DIST = [
    {"name": "Structuring", "value": 35},
    {"name": "Layering", "value": 25},
    {"name": "Trade-Based", "value": 15},
    {"name": "Rapid Movement", "value": 12},
    {"name": "Unusual Activity", "value": 8},
    {"name": "Third-Party", "value": 5},
]

FLAGGED_RULES = [
    {"rule": "Structuring Detection", "confidence": 96, "description": "34 deposits below $10,000 threshold"},
    {"rule": "CTR Threshold Avoidance", "confidence": 94, "description": "All amounts between $8,200-$9,900"},
    {"rule": "Multi-Branch Pattern", "confidence": 91, "description": "5 branches used within 12 days"},
    {"rule": "Velocity Anomaly", "confidence": 89, "description": "4,200% volume increase"},
    {"rule": "High-Risk Jurisdiction", "confidence": 85, "description": "Wire to Cayman Islands"},
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def fmt_currency(val):
    return f"${val:,.0f}"

def badge(text, style="status"):
    return f'<span class="badge badge-{style}">{text}</span>'

def risk_badge(level):
    return f'<span class="badge badge-{level}">{level}</span>'

def status_badge(status):
    return f'<span class="badge badge-status">{status.replace("_", " ")}</span>'


# ============================================================
# BACKEND FUNCTIONS (wired to real engine)
# ============================================================

def calculate_risk_score(data: dict) -> float:
    try:
        values = [data.get(f, 0) for f in FEATURES]
        X = np.array(values).reshape(1, -1)
        X_scaled = scaler.transform(X)
        prob = model.predict_proba(X_scaled)[0][1]
        return float(round(prob * 100, 2))
    except Exception as e:
        st.error(f"Model Error: {e}")
        return 0.0

def run_full_analysis(data: dict) -> dict:
    """Runs ML model + context engine + typology on a transaction row."""
    try:
        values = [data.get(f, 0) for f in FEATURES]
        X = np.array(values).reshape(1, -1)
        X_scaled = scaler.transform(X)
        prob = float(model.predict_proba(X_scaled)[0][1])
    except Exception as e:
        st.error(f"Model Error: {e}")
        return {}

    decision, signals = multi_signal_decision(prob, data)
    context_score, context_reasons = analyze_context(data)
    intent = infer_intent(data, prob)
    typology = classify_typology(data)
    reasons = generate_dynamic_reasons(data, prob)

    # Feature importance — top-10 contributors for this prediction
    try:
        importances = model.feature_importances_
        fi_pairs = sorted(zip(FEATURES, importances), key=lambda x: x[1], reverse=True)
        top_features = [
            {"feature": f, "importance": round(float(imp), 4), "value": round(float(data.get(f, 0)), 4)}
            for f, imp in fi_pairs[:10]
        ]
    except Exception:
        top_features = []

    return {
        "prob": prob,
        "risk_score": round(prob * 100, 2),
        "decision": decision,
        "signals": signals,
        "context_score": context_score,
        "context_reasons": context_reasons,
        "intent": intent,
        "typology": typology,
        "reasons": reasons,
        "top_features": top_features,
        "sar_text": generate_sar_report(data, prob),
    }

def generate_sar_narrative(data: dict, prob: float) -> dict:
    """Builds the 5-section narrative dict from real model output."""
    reasons = generate_dynamic_reasons(data, prob)
    recommendations = generate_recommendation()

    decision = "AUTO_SAR" if prob >= 0.85 else ("HUMAN_REVIEW" if prob >= 0.60 else "SAFE")
    intent   = infer_intent(data, prob)
    typology = classify_typology(data)

    amt            = data.get("amount_ngn", data.get("amount", 0))
    risk_pct       = round(prob * 100, 1)
    vel            = data.get("velocity_score", 0)
    txn_freq       = data.get("txn_freq", 0)
    foreign_txn    = data.get("foreign_txn", 0)
    layer          = round(data.get("layering_score", 0), 3)
    smurf          = round(data.get("smurfing_score", 0), 3)
    offshore       = round(data.get("offshore_score", 0), 3)
    burst          = round(data.get("burst_score", 0), 3)
    dev            = round(data.get("behavior_deviation", 0), 2)
    net_risk       = round(data.get("network_risk", 0), 1)
    cpty_risk      = data.get("counterparty_risk", 0)
    sal_ratio      = round(data.get("salary_vs_amount", 0), 2)
    persona_risk   = round(data.get("persona_fraud_risk", 0), 2)
    loc_risk       = round(data.get("location_fraud_risk", 0), 2)
    is_night       = bool(data.get("is_night", data.get("is_night_txn", 0)))
    is_weekend     = bool(data.get("is_weekend", 0))
    crypto         = bool(data.get("crypto_flag", 0))
    emergency      = bool(data.get("emergency_pattern", 0))
    repeat_spike   = bool(data.get("repeat_spike_pattern", 0))

    # Derive readable counterparty category from one-hot fields
    cpty_label = "Unknown"
    for cat in ["Shell", "Wallet", "Unknown", "Merchant", "Family", "Hospital"]:
        if data.get(f"counterparty_{cat}", 0) == 1:
            cpty_label = cat
            break

    # Derive readable channel / occupation from one-hot fields
    channel_label = "Unknown"
    for ch in ["ATM", "Branch", "Mobile", "Online", "POS"]:
        if data.get(f"channel_{ch}", 0) == 1:
            channel_label = ch
            break

    occ_label = "Unknown"
    for occ in ["Business", "Employee", "Politician", "Retiree", "Student", "Unemployed"]:
        if data.get(f"occupation_{occ}", 0) == 1:
            occ_label = occ
            break

    country_label = "Domestic"
    for c in ["NG", "US", "GB", "CN", "AE", "Other"]:
        if data.get(f"country_{c}", 0) == 1:
            country_label = c
            break

    timing_note = []
    if is_night:
        timing_note.append("outside regular business hours (night-time transaction)")
    if is_weekend:
        timing_note.append("on a weekend")
    timing_str = " and ".join(timing_note) if timing_note else "during standard business hours"

    rec_lines = "\n".join(f"  {i+1}. {r}" for i, r in enumerate(recommendations))

    # ── Section 1: Introduction ──────────────────────────────
    intro = (
        f"This Suspicious Activity Report (SAR) has been prepared by the SentinelAI AML Compliance "
        f"Platform following a fully automated multi-signal risk assessment conducted on "
        f"{datetime.now().strftime('%B %d, %Y')}. The assessment was triggered by a transaction "
        f"originating from a customer classified under the '{occ_label}' occupational segment, "
        f"executed via the '{channel_label}' channel, involving a counterparty entity categorised "
        f"as '{cpty_label}'.\n\n"
        f"The SentinelAI machine-learning engine assigned a fraud probability score of {risk_pct}%, "
        f"which exceeds the institution's established alert threshold. This score was derived from a "
        f"gradient-boosted (XGBoost) model trained on historical labelled transaction data encompassing "
        f"47 behavioural, network, and contextual features. The resulting risk classification is: "
        f"{'AUTO SAR — automatic filing is recommended' if decision == 'AUTO_SAR' else 'HUMAN REVIEW — analyst review is mandatory before filing' if decision == 'HUMAN_REVIEW' else 'LOW RISK — no immediate action required'}.\n\n"
        f"The primary fraud typology identified is '{typology}', and the inferred actor intent is "
        f"'{intent}'. This report documents all material findings and provides a structured audit trail "
        f"for regulatory review in accordance with applicable AML/CFT obligations."
    )

    # ── Section 2: Customer Profile ──────────────────────────
    cust = (
        f"The subject customer is profiled as a '{occ_label}' with transactions conducted predominantly "
        f"through the '{channel_label}' channel. The customer's transaction in focus was directed to a "
        f"counterparty entity of category '{cpty_label}' (country/region: {country_label}), which "
        f"carries an assigned counterparty risk score of {cpty_risk}. Counterparty categories such as "
        f"'Shell' and 'Unknown' are associated with elevated anonymity and obfuscation risk under "
        f"institutional typology guidelines.\n\n"
        f"The customer's persona-based fraud risk index is {persona_risk:.2f} (scale 0–1), and the "
        f"geographic location risk index is {loc_risk:.2f}. The salary-to-transaction amount ratio "
        f"is recorded at {sal_ratio:.2f}x, "
        f"{'indicating that the transaction amount significantly exceeds expected income-proportionate spending — a primary red flag for salary-disproportionate laundering schemes' if sal_ratio > 3 else 'which is within a moderate range relative to expected income levels'}.\n\n"
        f"The inferred actor intent for this subject is '{intent}'. "
        + (
            "A 'Primary Orchestrator' classification indicates the subject may be directing a broader "
            "network of financial activity, coordinating fund flows across multiple accounts or entities."
            if intent == "Primary Orchestrator" else
            "A 'Money Mule' classification suggests the subject may be knowingly or unknowingly "
            "receiving and forwarding illicit funds on behalf of a third party."
            if intent == "Money Mule" else
            "An 'Active Fraudster' classification indicates directly suspicious individual behaviour "
            "consistent with known fraud patterns in the training dataset."
            if intent == "Active Fraudster" else
            "A 'Victim' classification suggests the subject may be the target of authorised push payment "
            "(APP) fraud or social engineering, warranting protective intervention."
            if intent == "Victim" else
            "A 'Negligent' classification suggests the customer may have inadvertently participated in "
            "suspicious activity without direct criminal intent, though regulatory reporting obligations still apply."
        )
    )

    # ── Section 3: Transaction Analysis ─────────────────────
    txn = (
        f"The transaction under review involved an amount of NGN {amt:,.2f}, executed {timing_str}. "
        f"Transactions conducted outside business hours or on weekends are statistically associated "
        f"with a higher incidence of fraud and reduced oversight in manual controls.\n\n"
        f"Transaction velocity analysis reveals a velocity score of {vel}, with {txn_freq} transactions "
        f"recorded in the preceding 30-day window. "
        + (f"This volume exceeds the institution's velocity threshold of 30 transactions per month, "
           f"suggesting rapid or structured fund movement. " if txn_freq > 30 else
           f"Transaction frequency is within acceptable monthly parameters. ")
        +
        f"The behavioural deviation index is {dev:.2f}x, representing the extent to which current "
        f"spending deviates from the customer's established historical baseline. "
        + (f"A deviation above 1.5x is considered anomalous and indicative of account takeover, "
           f"external coercion, or deliberate obfuscation. " if dev > 1.5 else "")
        +
        f"\n\nPattern-based scoring has produced the following risk indicators: "
        f"Layering Score {layer} (threshold: 0.5), Smurfing/Structuring Score {smurf} "
        f"(threshold: 0.5), Offshore Routing Score {offshore} (threshold: 0.5), and "
        f"Burst Activity Score {burst} (threshold: 0.5). "
        + (f"Elevated layering scores suggest funds may have been routed through intermediate accounts "
           f"to obscure their origin. " if layer > 0.5 else "")
        + (f"Smurfing scores above 0.5 indicate a pattern of splitting transactions below reporting "
           f"thresholds to avoid regulatory detection. " if smurf > 0.5 else "")
        + (f"Offshore routing was detected, suggesting funds may be transiting through jurisdictions "
           f"with weaker AML controls. " if offshore > 0.5 else "")
        +
        f"\n\nThe subject has recorded {foreign_txn} cross-border or foreign transactions. "
        + (f"This volume is consistent with Cross-Border Laundering typologies under FATF guidance. "
           if foreign_txn > 15 else "")
        + (f"Cryptocurrency involvement has been flagged, introducing heightened anonymity and "
           f"traceability risk. " if crypto else "")
        + (f"A repeat spike pattern has been identified, indicating recurrent bursts of high-value "
           f"activity that may be deliberately timed. " if repeat_spike else "")
        + (f"An emergency transaction pattern was detected; while this may reflect legitimate urgent "
           f"need, it can also be exploited in social engineering fraud scenarios. " if emergency else "")
    )

    # ── Section 4: Suspicious Indicators ────────────────────
    indicators = (
        f"The following risk indicators were identified during the automated assessment. Each indicator "
        f"has been evaluated against the institution's rule-based thresholds and the model's feature "
        f"importance rankings:\n\n"
    )
    indicator_details = {
        "Transaction amount significantly higher than customer's usual pattern":
            f"The transaction amount of NGN {amt:,.0f} is {sal_ratio:.1f}x the customer's estimated salary/income baseline, which is a primary AML red flag.",
        "High transaction velocity indicating rapid fund movement":
            f"Velocity score of {vel} reflects rapid successive transactions, consistent with layering or structuring schemes.",
        "Layering pattern detected — funds moved through multiple accounts":
            f"Layering score of {layer:.3f} exceeds the 0.5 threshold, suggesting multi-hop fund movement designed to obscure the audit trail.",
        "Spending behavior deviates from historical customer profile":
            f"Behavioral deviation of {dev:.2f}x is above the 1.5x anomaly threshold, indicating a significant departure from established customer patterns.",
        "Multiple transactions observed within a short time window":
            f"{txn_freq} transactions within 30 days exceeds the velocity limit of 30, consistent with burst or smurfing activity.",
        "Transaction occurred during unusual hours":
            f"The transaction was initiated {timing_str}, outside of normal monitored periods, reducing real-time oversight.",
        "Crypto involvement detected — high anonymity risk":
            f"Cryptocurrency was involved in or adjacent to this transaction, introducing pseudonymous routing risk.",
        "Smurfing/structuring pattern — amounts split to avoid thresholds":
            f"Smurfing score of {smurf:.3f} suggests deliberate structuring of transaction amounts below regulatory reporting thresholds.",
        "Offshore transaction routing detected":
            f"Offshore score of {offshore:.3f} indicates routing through foreign or low-regulation jurisdictions.",
        "Burst transaction pattern — sudden spike in activity":
            f"Burst score of {burst:.3f} reflects a sudden spike in transaction activity inconsistent with the customer's profile.",
        "Extremely high fraud probability score":
            f"The model-assigned fraud probability of {risk_pct}% is in the highest risk tier, indicating strong multi-feature alignment with known fraud patterns.",
        "Multiple moderate risk indicators detected":
            f"No single dominant indicator was found, but the combination of moderate scores across multiple dimensions elevates the overall risk profile.",
    }
    for r in reasons:
        detail = indicator_details.get(r, "")
        indicators += f"• {r}\n"
        if detail:
            indicators += f"  — {detail}\n"
        indicators += "\n"

    indicators += (
        f"The network risk score of {net_risk} "
        + (f"exceeds the 200-point threshold for coordinated mule network activity, suggesting "
           f"this account may be part of a broader organised financial crime network." if net_risk > 200 else
           f"is within acceptable network risk parameters, though the account should continue to be monitored.")
    )

    # ── Section 5: Conclusion ─────────────────────────────────
    conc = (
        f"On the basis of the multi-signal assessment conducted by the SentinelAI AML platform, "
        f"the subject transaction presents a fraud probability score of {risk_pct}% and has triggered "
        f"a total of {len(reasons)} distinct risk indicators. The fraud typology is classified as "
        f"'{typology}' and the inferred subject intent is '{intent}'.\n\n"
        f"The system recommendation is: {decision.replace('_', ' ')}. "
        + (
            "An automatic SAR filing is warranted given the volume and severity of signals detected. "
            "The combination of high probability, multiple threshold breaches, and network risk "
            "indicators collectively satisfy the criteria for mandatory reporting under applicable "
            "financial intelligence unit (FIU) guidelines."
            if decision == "AUTO_SAR" else
            "Human review is required before a filing decision is made. A qualified compliance "
            "analyst should examine the flagged indicators, review the customer's account history, "
            "and determine whether the evidence threshold for SAR filing has been met."
            if decision == "HUMAN_REVIEW" else
            "The transaction does not currently meet the threshold for mandatory SAR filing. "
            "Continued monitoring of the account is recommended given the moderate risk signals observed."
        )
        + f"\n\nRecommended immediate actions:\n{rec_lines}\n\n"
        f"This report should be reviewed by a senior compliance officer prior to submission. All "
        f"supporting transaction data, model output, and audit logs are retained in the SentinelAI "
        f"platform and are available for regulatory inspection upon request. Filing, if required, "
        f"should be completed within the institution's mandated reporting window."
    )

    return {
        "introduction":          intro,
        "customerProfile":       cust,
        "transactionAnalysis":   txn,
        "suspiciousIndicators":  indicators,
        "conclusion":            conc,
    }

def save_case_to_db(row: dict, result: dict) -> bool:
    """Saves case to MongoDB Atlas with graceful fallback."""
    try:
        from pymongo import MongoClient
        client = MongoClient(
            "mongodb+srv://kritika:Urvashi08@cluster0.scgtkxp.mongodb.net/",
            serverSelectionTimeoutMS=3000
        )
        db = client["aml_bank"]
        collection = db["sar_cases"] if result.get("decision") == "AUTO_SAR" else db["human_cases"]
        doc = {**row, **result, "stored_at": str(datetime.now())}
        doc = {k: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for k, v in doc.items()}
        collection.insert_one(doc)
        client.close()
        return True
    except Exception:
        return False  # Silently fall back — CSV already saved

def get_audit_logs() -> list:
    """Reads real audit log entries from audit_logs.json."""
    audit_path = os.path.join(os.path.dirname(__file__), "audit_logs.json")
    try:
        with open(audit_path, "r") as f:
            return json.load(f)
    except Exception:
        return []


def _normalise_logs(logs: list) -> list:
    """Backfill missing 'event' field on old-format entries."""
    for e in logs:
        if "event" not in e and "fraud_probability" in e:
            e["event"] = "DECISION"
    return logs


def build_live_cases() -> list:
    """Build Cases list from real DECISION events in audit_logs.json."""
    logs = _normalise_logs(get_audit_logs())
    cases = []
    for entry in logs:
        if entry.get("event") != "DECISION":
            continue
        risk_pct  = entry.get("risk_score_pct", 0)
        risk_level = "high" if risk_pct >= 70 else ("medium" if risk_pct >= 40 else "low")
        decision  = entry.get("decision", "")
        status    = "escalated" if decision == "AUTO_SAR" else ("under_review" if decision == "HUMAN_REVIEW" else "closed")
        snap      = entry.get("txn_snapshot", {})
        amt       = float(snap.get("amount_ngn", snap.get("amount", 0)) or 0)
        signals   = entry.get("signals_triggered", [])
        typology  = signals[0]["signal"] if signals else (entry.get("reasons", ["General"])[0][:40] if entry.get("reasons") else "General")
        summary   = " | ".join(entry.get("reasons", [])) or "Automated risk assessment."
        cases.append({
            "id":               entry["customer_id"],
            "caseNumber":       entry["customer_id"],
            "customerName":     entry["customer_id"],
            "customerId":       entry["customer_id"],
            "status":           status,
            "riskLevel":        risk_level,
            "assignedTo":       entry.get("analyst", "system"),
            "createdAt":        entry.get("time", "")[:10],
            "updatedAt":        entry.get("time", "")[:10],
            "type":             typology,
            "totalAmount":      amt,
            "transactionCount": int(snap.get("txn_freq", 1) or 1),
            "summary":          summary[:250],
        })
    return cases


def build_live_alerts() -> list:
    """Build Alerts list from DECISION events that triggered signals."""
    logs = _normalise_logs(get_audit_logs())
    alerts = []
    for entry in logs:
        if entry.get("event") != "DECISION":
            continue
        signals  = entry.get("signals_triggered", [])
        if not signals:
            continue
        risk_pct = entry.get("risk_score_pct", 0)
        severity = "critical" if risk_pct >= 80 else ("high" if risk_pct >= 60 else ("medium" if risk_pct >= 40 else "low"))
        decision = entry.get("decision", "")
        status   = "new" if decision == "AUTO_SAR" else ("acknowledged" if decision == "HUMAN_REVIEW" else "resolved")
        for sig in signals:
            alerts.append({
                "id":          f"{entry['customer_id']}_{sig['signal'].replace(' ','_')}",
                "caseId":      entry["customer_id"],
                "severity":    severity,
                "type":        sig["signal"],
                "description": sig.get("detail", ""),
                "createdAt":   entry.get("time", "")[:10],
                "status":      status,
                "tags":        [sig["signal"].lower().replace(" ", "-"), decision.lower().replace("_", "-")],
            })
    return alerts


def build_live_reports() -> list:
    """
    Build Reports list from audit log.
    - Every DECISION event creates a report (draft / under_review).
    - A corresponding APPROVAL event upgrades the status to 'filed'
      and attaches the final narrative.
    - Old entries without an 'event' key are treated as DECISION events
      if they contain 'fraud_probability'.
    """
    logs = _normalise_logs(get_audit_logs())

    decisions  = [e for e in logs if e.get("event") == "DECISION"]
    approvals  = {e["customer_id"]: e for e in logs if e.get("event") == "APPROVAL"}

    seen    = set()
    reports = []
    for dec in decisions:
        case_id = dec.get("customer_id", "")
        if not case_id or case_id in seen:
            continue
        seen.add(case_id)

        risk_pct  = dec.get("risk_score_pct", round(dec.get("fraud_probability", 0) * 100, 2))
        decision  = dec.get("decision", "")

        approval  = approvals.get(case_id)
        if approval:
            status    = "filed"
            updated   = approval.get("time", dec.get("time", ""))[:10]
            filed_by  = approval.get("analyst", "system")
            narrative = {k: v for k, v in approval.get("narrative_snapshot", {}).items() if not k.startswith("_")}
        else:
            status    = "under_review" if decision == "HUMAN_REVIEW" else ("escalated" if decision == "AUTO_SAR" else "draft")
            updated   = dec.get("time", "")[:10]
            filed_by  = dec.get("analyst", "system")
            narrative = {}   # no approved narrative yet

        reports.append({
            "id":           case_id,
            "caseId":       case_id,
            "caseNumber":   case_id,
            "customerName": case_id,
            "status":       status,
            "riskScore":    risk_pct,
            "createdAt":    dec.get("time", "")[:10],
            "updatedAt":    updated,
            "filedBy":      filed_by,
            "narrative":    narrative,
            "decision":     decision,
        })

    return sorted(reports, key=lambda r: r["createdAt"], reverse=True)


def get_all_cases() -> list:
    return build_live_cases()


def get_all_alerts() -> list:
    return build_live_alerts()


def get_all_reports() -> list:
    return build_live_reports()


def build_ai_insights(cases: list, alerts: list) -> list:
    """Generate AI insight cards from real audit log data."""
    logs       = get_audit_logs()
    decisions  = [e for e in logs if e.get("event") == "DECISION"]
    approvals  = [e for e in logs if e.get("event") == "APPROVAL"]
    insights   = []

    if not decisions:
        return []

    # Insight 1: highest risk case
    highest = max(decisions, key=lambda e: e.get("risk_score_pct", 0), default=None)
    if highest and highest.get("risk_score_pct", 0) >= 60:
        pct      = highest.get("risk_score_pct", 0)
        signals  = highest.get("signals_triggered", [])
        sig_name = signals[0]["signal"] if signals else "Multi-signal"
        insights.append({
            "style": "insight-high",
            "color": "var(--risk-high)",
            "title": f"{sig_name} Detected",
            "detail": f"Case {highest['customer_id']} scored {pct}% — {len(signals)} signal(s) triggered. Immediate review recommended.",
        })

    # Insight 2: velocity / frequency anomalies
    high_vel = [e for e in decisions if e.get("txn_snapshot", {}).get("txn_freq", 0) > 20]
    if high_vel:
        insights.append({
            "style": "insight-medium",
            "color": "var(--risk-medium)",
            "title": "Velocity Anomaly",
            "detail": f"{len(high_vel)} case(s) show transaction frequency above 20/month, indicating potential rapid fund movement.",
        })

    # Insight 3: SAR-ready count
    sar_ready = [e for e in decisions if e.get("decision") == "AUTO_SAR"]
    review    = [e for e in decisions if e.get("decision") == "HUMAN_REVIEW"]
    if sar_ready or review:
        insights.append({
            "style": "insight-accent",
            "color": "var(--accent)",
            "title": "SAR Ready",
            "detail": f"{len(sar_ready)} case(s) flagged AUTO_SAR and {len(review)} pending HUMAN_REVIEW. {len(approvals)} case(s) already approved.",
        })

    # Insight 4: crypto / offshore
    crypto_cases = [e for e in decisions if e.get("txn_snapshot", {}).get("crypto_flag", 0) == 1]
    if crypto_cases:
        insights.append({
            "style": "insight-medium",
            "color": "var(--risk-medium)",
            "title": "Crypto Exposure",
            "detail": f"{len(crypto_cases)} case(s) involve cryptocurrency transactions — elevated anonymity and traceability risk.",
        })

    return insights[:3]   # cap at 3 for dashboard layout


def build_analytics_data():
    """Build MONTHLY_RISK, CASE_VOLUME, and TYPOLOGY_DIST from real audit log data."""
    from collections import defaultdict
    logs      = get_audit_logs()
    decisions = [e for e in logs if e.get("event") == "DECISION"]
    approvals = [e for e in logs if e.get("event") == "APPROVAL"]

    monthly_risk  = defaultdict(lambda: {"high": 0, "medium": 0, "low": 0})
    monthly_cases = defaultdict(int)
    monthly_sars  = defaultdict(int)
    typology_cnt  = defaultdict(int)

    for entry in decisions:
        ts    = entry.get("time", "")[:7]           # "YYYY-MM"
        label = ts[5:7] + "/" + ts[2:4]             # "MM/YY"
        pct   = entry.get("risk_score_pct", 0)
        level = "high" if pct >= 70 else ("medium" if pct >= 40 else "low")
        monthly_risk[label][level]  += 1
        monthly_cases[label]        += 1
        if entry.get("decision") == "AUTO_SAR":
            monthly_sars[label]     += 1

        # Typology from first signal or fallback
        signals = entry.get("signals_triggered", [])
        typ     = signals[0]["signal"] if signals else "General"
        typology_cnt[typ] += 1

    for entry in approvals:
        ts    = entry.get("time", "")[:7]
        label = ts[5:7] + "/" + ts[2:4]
        monthly_sars[label] += 1

    all_months = sorted(set(list(monthly_risk.keys()) + list(monthly_cases.keys())))

    monthly_risk_list = [
        {"month": m, "high": monthly_risk[m]["high"], "medium": monthly_risk[m]["medium"], "low": monthly_risk[m]["low"]}
        for m in all_months
    ]
    case_volume_list = [
        {"month": m, "cases": monthly_cases[m], "sars": monthly_sars.get(m, 0)}
        for m in all_months
    ]
    typology_list = [{"name": k, "value": v} for k, v in sorted(typology_cnt.items(), key=lambda x: -x[1])]

    # Fall back to static demo data if no real data exists yet
    if not monthly_risk_list:
        monthly_risk_list = MONTHLY_RISK
    if not case_volume_list:
        case_volume_list = CASE_VOLUME
    if not typology_list:
        typology_list = TYPOLOGY_DIST

    return monthly_risk_list, case_volume_list, typology_list


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "selected_case" not in st.session_state:
    st.session_state.selected_case = None
if "selected_report" not in st.session_state:
    st.session_state.selected_report = None
if "sar_narrative" not in st.session_state:
    st.session_state.sar_narrative = {
        "introduction": "", "customerProfile": "", "transactionAnalysis": "",
        "suspiciousIndicators": "", "conclusion": ""
    }
if "audit_logs" not in st.session_state:
    st.session_state.audit_logs = []
if "cases" not in st.session_state:
    st.session_state.cases = []
if "last_analysis" not in st.session_state:
    st.session_state.last_analysis = {}
if "current_case_id" not in st.session_state:
    st.session_state.current_case_id = None
if "original_narrative" not in st.session_state:
    st.session_state.original_narrative = {}
if "user_name" not in st.session_state:
    st.session_state.user_name = "Sarah Chen"
if "user_role" not in st.session_state:
    st.session_state.user_role = "analyst"


# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:8px;">
        <div style="width:36px; height:36px; background:var(--premium); border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:18px;">🛡️</div>
        <div>
            <div style="font-family:'Playfair Display',serif; font-weight:700; font-size:1.1rem; color:#F7F5F2;">SentinelAI</div>
            <div style="font-size:0.7rem; color:rgba(232,228,223,0.6);">AML Compliance</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    NAV_PAGES  = ["Dashboard", "Cases", "Alerts", "Reports"]
    TOOL_PAGES = ["Generate SAR", "Audit Trail", "Analytics"]
    icons = {
        "Dashboard":   "📊", "Cases":       "📁", "Alerts":     "🔔",
        "Reports":     "📄", "Generate SAR":"✍️", "Audit Trail":"🔍",
        "Analytics":   "📈", "Settings":    "⚙️",
    }

    # ── Main navigation ───────────────────────────────────────
    st.markdown("<div style='font-size:0.68rem; color:rgba(232,228,223,0.4); text-transform:uppercase; letter-spacing:0.1em; margin:4px 0 4px 8px;'>Navigation</div>", unsafe_allow_html=True)
    for p in NAV_PAGES:
        if st.button(f"{icons[p]}  {p}", key=f"nav_{p}", use_container_width=True,
                     type="primary" if st.session_state.page == p else "secondary"):
            st.session_state.page = p
            st.session_state.selected_case = None
            st.session_state.selected_report = None
            st.rerun()

    # ── Tools section ─────────────────────────────────────────
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
    _tool_active = st.session_state.page in TOOL_PAGES
    with st.expander("🛠️  Tools", expanded=_tool_active):
        for p in TOOL_PAGES:
            if st.button(f"{icons[p]}  {p}", key=f"nav_{p}", use_container_width=True,
                         type="primary" if st.session_state.page == p else "secondary"):
                st.session_state.page = p
                st.session_state.selected_case = None
                st.session_state.selected_report = None
                st.rerun()

    # ── Settings ──────────────────────────────────────────────
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    if st.button(f"{icons['Settings']}  Settings", key="nav_Settings", use_container_width=True,
                 type="primary" if st.session_state.page == "Settings" else "secondary"):
        st.session_state.page = "Settings"
        st.session_state.selected_case = None
        st.session_state.selected_report = None
        st.rerun()

    st.markdown("---")
    dark_icon = "☀️  Light Mode" if st.session_state.dark_mode else "🌙  Dark Mode"
    if st.button(dark_icon, key="nav_dark_toggle", use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()
    st.markdown("---")
    initials = "".join(w[0] for w in st.session_state.user_name.split())
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:12px; padding:8px;">
        <div style="width:32px; height:32px; background:rgba(46,144,250,0.2); border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.75rem; font-weight:600;">{initials}</div>
        <div>
            <div style="font-size:0.85rem; font-weight:500;">{st.session_state.user_name}</div>
            <div style="font-size:0.7rem; color:rgba(232,228,223,0.5);">{st.session_state.user_role.replace('_',' ').title()}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# PAGE: DASHBOARD
# ============================================================
def page_dashboard():
    first = st.session_state.user_name.split()[0]
    st.markdown(f"# Welcome back, {first}")
    st.markdown('<p class="subtitle">Here\'s your compliance overview for today.</p>', unsafe_allow_html=True)

    _cases = get_all_cases()
    _alerts = get_all_alerts()
    _reports = get_all_reports()
    high = sum(1 for c in _cases if c["riskLevel"] == "high")
    med = sum(1 for c in _cases if c["riskLevel"] == "medium")
    low = sum(1 for c in _cases if c["riskLevel"] == "low")
    new_alerts = sum(1 for a in _alerts if a["status"] == "new")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card risk-border-high"><div class="metric-label">High Risk Cases</div><div class="metric-value">{high}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card risk-border-medium"><div class="metric-label">Medium Risk Cases</div><div class="metric-value">{med}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card risk-border-low"><div class="metric-label">Low Risk Cases</div><div class="metric-value">{low}</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card risk-border-accent"><div class="metric-label">Pending Alerts</div><div class="metric-value">{new_alerts}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        insights = build_ai_insights(_cases, _alerts)
        insight_html = '<div class="card"><div class="card-header">✨ AI Insights</div>'
        if insights:
            for ins in insights:
                insight_html += f"""
                <div class="{ins['style']}">
                    <div style="font-weight:600; color:{ins['color']}; font-size:0.85rem;">{ins['title']}</div>
                    <div style="font-size:0.8rem; color:var(--muted); margin-top:4px;">{ins['detail']}</div>
                </div>"""
        else:
            insight_html += '<div style="font-size:0.82rem; color:var(--muted); padding:12px;">No insights yet. Run an analysis in Generate SAR to populate this section.</div>'
        insight_html += '</div>'
        st.markdown(insight_html, unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card"><div class="card-header">Recent Alerts</div>', unsafe_allow_html=True)
        if _alerts:
            for a in _alerts[:5]:
                st.markdown(f"""
                <div style="display:flex; align-items:flex-start; gap:12px; padding:10px; border-radius:8px; margin-bottom:4px;">
                    {risk_badge(a['severity'])}
                    <div style="min-width:0;">
                        <div style="font-size:0.85rem; font-weight:500;">{a['type']}</div>
                        <div style="font-size:0.75rem; color:var(--muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width:200px;">{a['description']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="font-size:0.82rem; color:var(--muted); padding:12px;">No alerts yet. Run an analysis to generate real alerts.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="card"><div class="card-header">📄 Recent Reports</div>', unsafe_allow_html=True)
        if _reports:
            for r in _reports[:5]:
                st.markdown(f"""
                <div style="display:flex; justify-content:space-between; align-items:center; padding:10px; border-radius:8px; margin-bottom:4px;">
                    <div>
                        <div style="font-size:0.85rem; font-weight:500;">{r['caseNumber']}</div>
                        <div style="font-size:0.75rem; color:var(--muted);">{r['customerName']}</div>
                    </div>
                    <div style="text-align:right;">
                        {status_badge(r['status'])}
                        <div style="font-size:0.7rem; color:var(--muted); margin-top:4px;">{r['updatedAt']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="font-size:0.82rem; color:var(--muted); padding:12px;">No filed reports yet. Approve a case to create a report.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Quick Access Tools ────────────────────────────────────
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    hdr_col, btn_col = st.columns([3, 1])
    with hdr_col:
        st.markdown("### 🛠️ Quick Access")
        st.markdown('<p class="subtitle" style="margin-bottom:0;">Jump directly to your compliance tools.</p>', unsafe_allow_html=True)
    with btn_col:
        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
        if st.button("☰  Open Sidebar", key="dash_open_sidebar", use_container_width=True):
            # JS clicks the Streamlit sidebar expand button (works when sidebar is collapsed)
            st_components.html("""
            <script>
                (function() {
                    const doc = window.parent.document;
                    // Try the collapsed-control button first
                    let btn = doc.querySelector('[data-testid="stSidebarCollapsedControl"] button');
                    // Fallback: any button with aria-label containing "sidebar"
                    if (!btn) {
                        doc.querySelectorAll('button').forEach(b => {
                            if ((b.getAttribute('aria-label') || '').toLowerCase().includes('sidebar')) btn = b;
                        });
                    }
                    if (btn) btn.click();
                })();
            </script>
            """, height=0, scrolling=False)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown("""
        <div class="card" style="text-align:center; padding:28px 16px;">
            <div style="font-size:2rem; margin-bottom:10px;">✍️</div>
            <div style="font-weight:700; font-size:1rem; margin-bottom:6px;">Generate SAR</div>
            <div style="font-size:0.8rem; color:var(--muted);">Input transaction data, run the ML model, and generate a full AI-written SAR narrative ready for analyst review.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Generate SAR →", key="dash_tool_sar", use_container_width=True):
            st.session_state.page = "Generate SAR"
            st.rerun()
    with t2:
        st.markdown("""
        <div class="card" style="text-align:center; padding:28px 16px;">
            <div style="font-size:2rem; margin-bottom:10px;">🔍</div>
            <div style="font-weight:700; font-size:1rem; margin-bottom:6px;">Audit Trail</div>
            <div style="font-size:0.8rem; color:var(--muted);">Review the full decision history for any case — signals triggered, feature importances, analyst edits, and approvals.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Audit Trail →", key="dash_tool_audit", use_container_width=True):
            st.session_state.page = "Audit Trail"
            st.rerun()
    with t3:
        st.markdown("""
        <div class="card" style="text-align:center; padding:28px 16px;">
            <div style="font-size:2rem; margin-bottom:10px;">📈</div>
            <div style="font-weight:700; font-size:1rem; margin-bottom:6px;">Analytics</div>
            <div style="font-size:0.8rem; color:var(--muted);">Explore risk trends, case volumes by month, SAR filing rates, and typology distribution across all analysed cases.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Analytics →", key="dash_tool_analytics", use_container_width=True):
            st.session_state.page = "Analytics"
            st.rerun()


# ============================================================
# PAGE: CASES
# ============================================================
def page_cases():
    st.markdown("# Cases")
    st.markdown('<p class="subtitle">Manage and review suspicious activity cases.</p>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("🔍 Search cases...", key="case_search", label_visibility="collapsed", placeholder="Search cases...")
    with col2:
        risk_filter = st.selectbox("Risk", ["all", "high", "medium", "low"], key="case_risk_filter", label_visibility="collapsed")

    all_cases = get_all_cases()
    if not all_cases:
        st.info("No cases yet. Run an analysis in Generate SAR to create a real case.")
        return

    filtered = [c for c in all_cases
                if (not search or search.lower() in c["customerName"].lower() or search.lower() in c["caseNumber"].lower())
                and (risk_filter == "all" or c["riskLevel"] == risk_filter)]

    # Build table HTML
    rows = ""
    for c in filtered:
        rows += f"""<tr>
            <td class="link-cell">{c['caseNumber']}</td>
            <td style="font-weight:500;">{c['customerName']}</td>
            <td>{c['type']}</td>
            <td>{risk_badge(c['riskLevel'])}</td>
            <td>{status_badge(c['status'])}</td>
            <td>{fmt_currency(c['totalAmount'])}</td>
            <td style="color:var(--muted);">{c['assignedTo']}</td>
            <td style="color:var(--muted); font-size:0.8rem;">{c['updatedAt']}</td>
        </tr>"""

    st.markdown(f"""
    <div class="card" style="padding:0; overflow:hidden;">
        <table class="styled-table">
            <thead><tr>
                <th>Case #</th><th>Customer</th><th>Type</th><th>Risk</th><th>Status</th><th>Amount</th><th>Assigned To</th><th>Updated</th>
            </tr></thead>
            <tbody>{rows}</tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)

    # Case selection
    case_opts = {c["caseNumber"]: c["id"] for c in filtered}
    selected = st.selectbox("View case details:", ["Select a case..."] + list(case_opts.keys()), key="case_select")
    if selected != "Select a case...":
        st.session_state.selected_case = case_opts[selected]
        st.session_state.page = "Case Detail"
        st.rerun()


# ============================================================
# PAGE: CASE DETAIL
# ============================================================
def page_case_detail():
    case_id = st.session_state.selected_case
    case = next((c for c in get_all_cases() if c["id"] == case_id), None)
    if not case:
        st.error("Case not found.")
        return

    if st.button("← Back to Cases"):
        st.session_state.page = "Cases"
        st.session_state.selected_case = None
        st.rerun()

    st.markdown(f"# {case['caseNumber']}")
    st.markdown(f'<p class="subtitle">{case["customerName"]}</p>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-label">RISK LEVEL</div><div style="margin-top:8px;">{risk_badge(case["riskLevel"])}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-label">STATUS</div><div style="margin-top:8px;">{status_badge(case["status"])}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-label">TOTAL AMOUNT</div><div class="metric-value" style="font-size:1.4rem;">{fmt_currency(case["totalAmount"])}</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="metric-label">TRANSACTIONS</div><div class="metric-value" style="font-size:1.4rem;">{case["transactionCount"]}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # Case summary
    st.markdown(f"""
    <div class="card">
        <div class="card-header">👤 Case Summary</div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px;">
            <div><span style="color:var(--muted); font-size:0.85rem;">Customer ID:</span> <span style="font-weight:500; margin-left:8px;">{case['customerId']}</span></div>
            <div><span style="color:var(--muted); font-size:0.85rem;">Created:</span> <span style="font-weight:500; margin-left:8px;">{case['createdAt']}</span></div>
            <div><span style="color:var(--muted); font-size:0.85rem;">Type:</span> <span style="font-weight:500; margin-left:8px;">{case['type']}</span></div>
            <div><span style="color:var(--muted); font-size:0.85rem;">Updated:</span> <span style="font-weight:500; margin-left:8px;">{case['updatedAt']}</span></div>
            <div><span style="color:var(--muted); font-size:0.85rem;">Assigned To:</span> <span style="font-weight:500; margin-left:8px;">{case['assignedTo']}</span></div>
        </div>
        <div style="margin-top:16px; background:rgba(0,0,0,0.02); border-radius:8px; padding:16px; font-size:0.85rem; color:var(--muted);">{case['summary']}</div>
    </div>
    """, unsafe_allow_html=True)

    # Transactions
    txns = [t for t in TRANSACTIONS if t.get("caseId") == case_id]
    if txns:
        rows = ""
        for t in txns:
            flag_html = f'<span class="flag-cell">⚠ {t["reason"]}</span>' if t["flag"] else ""
            rows += f"<tr><td>{t['date']}</td><td>{t['type']}</td><td style='font-weight:500;'>{fmt_currency(t['amount'])}</td><td style='color:var(--muted);'>{t['from']}</td><td style='color:var(--muted);'>{t['to']}</td><td>{t['desc']}</td><td>{flag_html}</td></tr>"

        st.markdown(f"""
        <div class="card" style="padding:0; overflow:hidden;">
            <div class="card-header" style="padding:20px 24px 12px;">Transactions</div>
            <table class="styled-table">
                <thead><tr><th>Date</th><th>Type</th><th>Amount</th><th>From</th><th>To</th><th>Description</th><th>Flag</th></tr></thead>
                <tbody>{rows}</tbody>
            </table>
        </div>
        """, unsafe_allow_html=True)

    # Related alerts
    case_alerts = [a for a in get_all_alerts() if a.get("caseId") == case_id]
    if case_alerts:
        st.markdown('<div class="card"><div class="card-header">Related Alerts</div>', unsafe_allow_html=True)
        for a in case_alerts:
            tags_html = " ".join(f'<span class="badge badge-tag">{t}</span>' for t in a["tags"])
            st.markdown(f"""
            <div style="display:flex; gap:12px; align-items:flex-start; padding:12px; border:1px solid var(--border); border-radius:8px; margin-bottom:8px;">
                {risk_badge(a['severity'])}
                <div style="flex:1;">
                    <div style="font-weight:500; font-size:0.85rem;">{a['type']}</div>
                    <div style="font-size:0.8rem; color:var(--muted); margin-top:4px;">{a['description']}</div>
                    <div style="margin-top:8px; display:flex; gap:6px; flex-wrap:wrap;">{tags_html}</div>
                </div>
                <span style="font-size:0.75rem; color:var(--muted);">{a['createdAt']}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# PAGE: ALERTS
# ============================================================
def page_alerts():
    st.markdown("# Alerts")
    st.markdown('<p class="subtitle">Monitor and manage suspicious activity alerts.</p>', unsafe_allow_html=True)

    _all_alerts = get_all_alerts()
    _all_cases  = get_all_cases()
    if not _all_alerts:
        st.info("No alerts yet. Run an analysis in Generate SAR to create real alerts.")
        return
    for a in _all_alerts:
        tags_html = " ".join(f'<span class="badge badge-tag">{t}</span>' for t in a.get("tags", []))
        case = next((c for c in _all_cases if c["id"] == a.get("caseId")), None)
        case_name = case["customerName"] if case else a.get("caseId", "Unknown")

        st.markdown(f"""
        <div class="card" style="display:flex; gap:16px; align-items:flex-start;">
            <div>{risk_badge(a['severity'])}</div>
            <div style="flex:1;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-weight:600;">{a['type']}</span>
                    {status_badge(a['status'])}
                </div>
                <div style="font-size:0.85rem; color:var(--muted); margin-top:6px;">{a['description']}</div>
                <div style="font-size:0.8rem; color:var(--muted); margin-top:4px;">Customer: {case_name}</div>
                <div style="margin-top:8px; display:flex; gap:6px; flex-wrap:wrap;">{tags_html}</div>
            </div>
            <div style="font-size:0.75rem; color:var(--muted); white-space:nowrap;">{a['createdAt']}</div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# PAGE: REPORTS
# ============================================================
def page_reports():
    st.markdown("# Reports")
    st.markdown('<p class="subtitle">View and manage SAR reports.</p>', unsafe_allow_html=True)

    _all_reports = get_all_reports()
    if not _all_reports:
        st.info("No filed reports yet. Approve a case in Generate SAR to create a real report.")
        return
    for r in _all_reports:
        score_color = "var(--risk-high)" if r["riskScore"] >= 70 else ("var(--risk-medium)" if r["riskScore"] >= 40 else "var(--risk-low)")
        filed_by = f" • Filed by {r.get('filedBy', '')}" if r.get("filedBy") else ""

        st.markdown(f"""
        <div class="card" style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <div style="font-weight:600; font-size:1rem;">{r['caseNumber']}</div>
                <div style="font-size:0.85rem; color:var(--muted); margin-top:2px;">{r['customerName']}{filed_by}</div>
            </div>
            <div style="display:flex; align-items:center; gap:24px;">
                <div style="text-align:center;">
                    <div style="font-size:0.7rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.05em;">Risk Score</div>
                    <div style="font-weight:700; font-size:1.3rem; color:{score_color};">{r['riskScore']}</div>
                </div>
                {status_badge(r['status'])}
                <div style="font-size:0.75rem; color:var(--muted);">{r['updatedAt']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Report detail selector
    report_opts = {r["caseNumber"]: r["id"] for r in _all_reports}
    selected = st.selectbox("View report details:", ["Select a report..."] + list(report_opts.keys()), key="report_select")
    if selected != "Select a report...":
        st.session_state.selected_report = report_opts[selected]
        st.session_state.page = "Report Detail"
        st.rerun()


# ============================================================
# PAGE: REPORT DETAIL
# ============================================================
def page_report_detail():
    report_id = st.session_state.selected_report
    report = next((r for r in get_all_reports() if r["id"] == report_id), None)
    if not report:
        st.error("Report not found.")
        return

    if st.button("← Back to Reports"):
        st.session_state.page = "Reports"
        st.session_state.selected_report = None
        st.rerun()

    st.markdown(f"# {report['caseNumber']}")
    st.markdown(f'<p class="subtitle">{report["customerName"]} — SAR Report</p>', unsafe_allow_html=True)

    score_color = "var(--risk-high)" if report["riskScore"] >= 70 else ("var(--risk-medium)" if report["riskScore"] >= 40 else "var(--risk-low)")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-label">RISK SCORE</div><div style="font-family:Playfair Display,serif; font-size:2rem; font-weight:700; color:{score_color};">{report["riskScore"]}/100</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-label">STATUS</div><div style="margin-top:8px;">{status_badge(report["status"])}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-label">LAST UPDATED</div><div style="margin-top:8px; font-weight:500;">{report["updatedAt"]}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    narr = report.get("narrative", {})

    if not narr:
        # No approved narrative yet — show signals and reasons from the DECISION event
        all_logs  = get_audit_logs()
        dec_entry = next((e for e in all_logs
                          if e.get("event") == "DECISION" and e.get("customer_id") == report["id"]), {})
        signals   = dec_entry.get("signals_triggered", [])
        reasons   = dec_entry.get("reasons", [])
        st.markdown(f"""
        <div class="card" style="border-left:3px solid var(--risk-medium);">
            <div class="card-header">⚠️ Narrative Not Yet Available</div>
            <div style="font-size:0.85rem; color:var(--muted); margin-bottom:12px;">
                This case has not been approved yet. Go to <strong>Generate SAR</strong>,
                review the narrative, and click <strong>Approve &amp; Submit</strong> to file the report.
            </div>
            <div style="font-weight:600; font-size:0.85rem; margin-bottom:6px;">Decision: {report.get('decision','—')}</div>
            {"".join(f'<div style="font-size:0.82rem; color:var(--muted); padding:4px 0; border-bottom:1px solid var(--border);">• {r}</div>' for r in reasons)}
        </div>
        """, unsafe_allow_html=True)
    else:
        sections = [
            ("Introduction",          narr.get("introduction",         "")),
            ("Customer Profile",      narr.get("customerProfile",      "")),
            ("Transaction Analysis",  narr.get("transactionAnalysis",  "")),
            ("Suspicious Indicators", narr.get("suspiciousIndicators", "")),
            ("Conclusion",            narr.get("conclusion",           "")),
        ]
        for title, text in sections:
            if not text:
                continue
            display_text = str(text).replace("\n", "<br>")
            st.markdown(f"""
            <div class="card">
                <div class="card-header">{title}</div>
                <div style="font-size:0.9rem; line-height:1.8; color:var(--text); white-space:pre-wrap;">{display_text}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # Recover txn_snapshot for PDF from audit log if available
    all_logs   = _normalise_logs(get_audit_logs())
    dec_entry  = next((e for e in all_logs if e.get("event") == "DECISION" and e.get("customer_id") == report["id"]), {})
    txn_snap   = dec_entry.get("txn_snapshot", {})
    pdf_row    = txn_snap if txn_snap else {"amount": report.get("riskScore", 0) * 1000}
    already_filed = report.get("status") == "filed"

    # ── Action buttons ────────────────────────────────────────
    if not already_filed:
        st.markdown("""
        <div class="card" style="border-left:3px solid var(--accent); padding:14px 20px;">
            <div style="font-weight:600; font-size:0.9rem; margin-bottom:4px;">Ready to file this report?</div>
            <div style="font-size:0.82rem; color:var(--muted);">
                Review the narrative above, then click <strong>Approve &amp; File</strong> to mark this case as filed
                and lock the audit trail.
            </div>
        </div>
        """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("🔍 Audit Trail", use_container_width=True):
            st.session_state.current_case_id = report["id"]
            st.session_state.page = "Audit Trail"
            st.rerun()
    with col2:
        if st.button("✍️ Edit Narrative", use_container_width=True):
            st.session_state.page = "Generate SAR"
            st.rerun()
    with col3:
        if not already_filed:
            if st.button("✅ Approve & File", use_container_width=True, type="primary"):
                narrative_to_save = narr if narr else {}
                log_approval(
                    customer_id=report["id"],
                    analyst=st.session_state.user_name,
                    decision=report.get("decision", dec_entry.get("decision", "HUMAN_REVIEW")),
                    narrative_snapshot=narrative_to_save,
                )
                st.success(f"Case {report['id']} approved and filed by {st.session_state.user_name}.")
                st.rerun()
        else:
            st.markdown('<div style="font-size:0.82rem; color:var(--risk-low); padding:10px 0; text-align:center;">✅ Filed</div>', unsafe_allow_html=True)
    with col4:
        try:
            pdf_bytes = build_sar_pdf(
                narrative=narr if narr else {"introduction": "Narrative pending approval."},
                row=pdf_row,
                prob=report["riskScore"] / 100,
                case_number=report["caseNumber"],
            )
            st.download_button(
                label="📥 Download PDF",
                data=pdf_bytes,
                file_name=f"{report['caseNumber']}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.warning(f"PDF unavailable: {e}")


# ============================================================
# PAGE: GENERATE SAR
# ============================================================
def page_generate_sar():
    st.markdown("# Generate SAR")
    st.markdown('<p class="subtitle">AI-powered narrative generation with full explainability.</p>', unsafe_allow_html=True)

    # ── Transaction Input Form ────────────────────────────────
    with st.expander("📋 Transaction Input", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Amounts & Ratios**")
            amount            = st.number_input("Amount (₦)", min_value=0.0, value=500000.0, step=10000.0)
            salary            = st.number_input("Customer Salary (₦)", min_value=0.0, value=200000.0, step=10000.0)
            salary_vs_amount  = st.number_input("Salary vs Amount Ratio", min_value=0.0, value=2.5, step=0.5)
            rolling_24h       = st.number_input("Rolling 24h Amount (₦)", min_value=0.0, value=600000.0, step=10000.0)
            user_avg          = st.number_input("User Avg Amount (₦)", min_value=0.0, value=150000.0, step=10000.0)
            hist_max          = st.number_input("Historical Max Amount (₦)", min_value=0.0, value=400000.0, step=10000.0)
        with c2:
            st.markdown("**Behaviour Scores**")
            velocity_score    = st.number_input("Velocity Score", min_value=0.0, value=6.0, step=1.0)
            txn_freq          = st.number_input("Txn Frequency (30d)", min_value=0, value=15)
            foreign_txn       = st.number_input("Foreign Txn Count", min_value=0, value=2)
            behavior_dev      = st.slider("Behavior Deviation", 0.0, 5.0, 1.5)
            layering_score    = st.slider("Layering Score", 0.0, 1.0, 0.3)
            smurfing_score    = st.slider("Smurfing Score", 0.0, 1.0, 0.2)
            offshore_score    = st.slider("Offshore Score", 0.0, 1.0, 0.1)
            burst_score       = st.slider("Burst Score", 0.0, 1.0, 0.4)
        with c3:
            st.markdown("**Ratios & Flags**")
            crypto_ratio      = st.slider("Crypto Ratio", 0.0, 1.0, 0.0)
            foreign_ratio     = st.slider("Foreign Ratio", 0.0, 1.0, 0.1)
            night_ratio       = st.slider("Night Ratio", 0.0, 1.0, 0.2)
            same_amt_ratio    = st.slider("Same Amount Ratio", 0.0, 1.0, 0.1)
            vel_amt_ratio     = st.number_input("Velocity/Amount Ratio", min_value=0.0, value=0.01, step=0.01)
            round_amount      = int(st.checkbox("Round Amount", value=False))
            high_amount_flag  = int(st.checkbox("High Amount Flag", value=True))
            crypto_flag       = int(st.checkbox("Crypto Involved", value=False))
            is_night          = int(st.checkbox("Night Transaction", value=True))
            is_weekend        = int(st.checkbox("Weekend", value=False))
            new_country_flag  = int(st.checkbox("New Country", value=False))
            beyond_hist       = int(amount > hist_max)

    st.markdown("**Time & Pattern Signals**")
    t1, t2 = st.columns(2)
    with t1:
        unique_hours      = st.number_input("Unique Hours Active", min_value=0, value=8)
        time_diversity    = st.slider("Time Diversity", 0.0, 1.0, 0.5)
    with t2:
        time_ts           = st.number_input("Timestamp (epoch)", min_value=0.0, value=float(int(datetime.now().timestamp())))

    st.markdown("**Categorical Fields**")
    cat1, cat2, cat3, cat4 = st.columns(4)
    with cat1:
        occupation = st.selectbox("Occupation", ["Business", "Employee", "Freelancer"])
    with cat2:
        channel    = st.selectbox("Channel", ["Card", "Crypto", "UPI", "Wire"])
    with cat3:
        country    = st.selectbox("Country", ["India", "Singapore", "UAE", "UK", "USA"])
    with cat4:
        counterparty = st.selectbox("Counterparty", ["Family", "Hospital", "Merchant", "Shell", "Unknown", "Wallet"])

    # Build 47-feature vector with one-hot encoding
    txn_data = {
        "amount": amount, "foreign_txn": foreign_txn, "crypto_ratio": crypto_ratio,
        "salary": salary, "txn_freq": txn_freq, "salary_vs_amount": salary_vs_amount,
        "foreign_ratio": foreign_ratio, "high_amount_flag": high_amount_flag,
        "crypto_flag": crypto_flag, "velocity_score": velocity_score,
        "layering_score": layering_score, "round_amount": round_amount,
        "smurfing_score": smurfing_score, "offshore_score": offshore_score,
        "behavior_deviation": behavior_dev, "is_night": is_night,
        "night_ratio": night_ratio, "is_weekend": is_weekend,
        "burst_score": burst_score, "same_amount_ratio": same_amt_ratio,
        "new_country_flag": new_country_flag, "rolling_24h_amount": rolling_24h,
        "velocity_amount_ratio": vel_amt_ratio, "unique_hours": unique_hours,
        "time_diversity": time_diversity, "time_ts": time_ts,
        "user_avg_amount": user_avg, "historical_max": hist_max,
        "beyond_historical": beyond_hist,
        # one-hot occupation
        "occupation_Business":  int(occupation == "Business"),
        "occupation_Employee":  int(occupation == "Employee"),
        "occupation_Freelancer":int(occupation == "Freelancer"),
        # one-hot channel
        "channel_Card":  int(channel == "Card"),
        "channel_Crypto":int(channel == "Crypto"),
        "channel_UPI":   int(channel == "UPI"),
        "channel_Wire":  int(channel == "Wire"),
        # one-hot country
        "country_India":     int(country == "India"),
        "country_Singapore": int(country == "Singapore"),
        "country_UAE":       int(country == "UAE"),
        "country_UK":        int(country == "UK"),
        "country_USA":       int(country == "USA"),
        # one-hot counterparty
        "counterparty_Family":   int(counterparty == "Family"),
        "counterparty_Hospital": int(counterparty == "Hospital"),
        "counterparty_Merchant": int(counterparty == "Merchant"),
        "counterparty_Shell":    int(counterparty == "Shell"),
        "counterparty_Unknown":  int(counterparty == "Unknown"),
        "counterparty_Wallet":   int(counterparty == "Wallet"),
        # legacy context fields for care_model
        "emergency_pattern":   int(counterparty == "Hospital" and is_night),
        "repeat_spike_pattern":int(burst_score > 0.5),
        "counterparty_risk":   {"Family":10,"Hospital":0,"Merchant":20,"Wallet":40,"Shell":60,"Unknown":70}[counterparty],
        "network_risk":        velocity_score * txn_freq,
    }

    # ── Action Buttons ────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    with col1:
        gen_btn = st.button("✨ Generate SAR", use_container_width=True)
    with col2:
        save_btn = st.button("💾 Save Draft", use_container_width=True)
    with col3:
        approve_btn = st.button("✅ Approve Filing", use_container_width=True)

    if gen_btn:
        with st.spinner("Running ML model + context engine..."):
            result = run_full_analysis(txn_data)

        if result:
            prob   = result["prob"]
            risk   = result["risk_score"]
            decision = result["decision"]

            # Write to session state
            narrative = generate_sar_narrative(txn_data, prob)
            narrative["_prob"]     = prob
            narrative["_decision"] = decision
            narrative["_intent"]   = result["intent"]
            narrative["_typology"] = result["typology"]
            st.session_state.sar_narrative = narrative
            st.session_state.last_analysis = result
            st.session_state.cases.append({"risk": risk, "type": decision})

            # Generate a stable case ID for this session
            case_id = f"TXN-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            st.session_state.current_case_id = case_id
            # Store original AI narrative so we can diff edits later
            st.session_state.original_narrative = dict(narrative)
            # Force text area widget states to reflect the new narrative
            # (Streamlit ignores value= after first render; must write directly to widget keys)
            for _k in ["introduction","customerProfile","transactionAnalysis","suspiciousIndicators","conclusion"]:
                st.session_state[f"sar_{_k}"] = narrative.get(_k, "")
                st.session_state[f"saved_flag_{_k}"] = False

            # Log to audit trail — now with full context
            log_decision(
                customer_id=case_id,
                prob=prob,
                decision=decision,
                signals=result["signals"],
                reasons=result["reasons"],
                analyst=st.session_state.user_name,
                top_features=result.get("top_features", []),
                txn_snapshot={k: txn_data[k] for k in
                    ["amount", "velocity_score", "txn_freq", "behavior_deviation",
                     "layering_score", "smurfing_score", "offshore_score"]
                    if k in txn_data},
            )
            st.session_state.audit_logs.append({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "action": f"SAR Generated — Decision: {decision} (Risk: {risk}%)",
                "actor": st.session_state.user_name,
            })

            # Result banner
            col_a, col_b, col_c = st.columns(3)
            color = "#EF4444" if risk >= 80 else ("#F59E0B" if risk >= 60 else "#22C55E")
            col_a.markdown(f'<div class="metric-card" style="border-left:4px solid {color};"><div class="metric-label">RISK SCORE</div><div class="metric-value" style="color:{color};">{risk}%</div></div>', unsafe_allow_html=True)
            col_b.markdown(f'<div class="metric-card"><div class="metric-label">DECISION</div><div style="margin-top:8px; font-weight:700; font-size:1rem;">{decision}</div></div>', unsafe_allow_html=True)
            col_c.markdown(f'<div class="metric-card"><div class="metric-label">TYPOLOGY</div><div style="margin-top:8px; font-size:0.9rem; font-weight:500;">{result["typology"]}</div></div>', unsafe_allow_html=True)
            sig_names = ", ".join(s["signal"] for s in result["signals"]) or "None"
            st.success(f"Intent: {result['intent']}  |  Signals triggered ({len(result['signals'])}): {sig_names}")

    if save_btn:
        original = st.session_state.get("original_narrative", {})
        case_id  = st.session_state.get("current_case_id", "UNKNOWN")
        edited_sections = []

        for key in ["introduction","customerProfile","transactionAnalysis","suspiciousIndicators","conclusion"]:
            # Skip sections already saved individually via per-section button
            if st.session_state.get(f"saved_flag_{key}"):
                continue
            current_text  = st.session_state.get(f"sar_{key}", st.session_state.get("sar_narrative", {}).get(key, ""))
            original_text = original.get(key, "")
            if current_text.strip() != original_text.strip():
                log_human_edit(
                    customer_id=case_id,
                    section=key,
                    original_text=original_text,
                    edited_text=current_text,
                    analyst=st.session_state.user_name,
                )
                edited_sections.append(key)

        msg = f"Draft saved. Edits recorded for: {', '.join(edited_sections)}" if edited_sections else "Draft saved — all sections already saved or unchanged."
        st.session_state.audit_logs.append({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "action": msg, "actor": st.session_state.user_name
        })
        st.success(msg)

    if approve_btn:
        if st.session_state.last_analysis:
            # Sync latest edits
            narr_at_approval = dict(st.session_state.get("sar_narrative", {}))
            for key in ["introduction","customerProfile","transactionAnalysis","suspiciousIndicators","conclusion"]:
                if f"sar_{key}" in st.session_state:
                    narr_at_approval[key] = st.session_state[f"sar_{key}"]

            # Persist approval with narrative snapshot
            log_approval(
                customer_id=st.session_state.get("current_case_id", "UNKNOWN"),
                analyst=st.session_state.user_name,
                decision=st.session_state.last_analysis.get("decision", ""),
                narrative_snapshot=narr_at_approval,
            )
            saved = save_case_to_db(txn_data, st.session_state.last_analysis)
            db_msg = "Saved to MongoDB." if saved else "Saved to local audit log."
        else:
            db_msg = "No analysis to save — run Generate first."
        st.session_state.audit_logs.append({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "action": "Filing Approved", "actor": st.session_state.user_name
        })
        st.success(f"SAR approved for filing by {st.session_state.user_name}. {db_msg}")

    # PDF download is placed BELOW the editor so edits are captured — see end of page

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Narrative Editor + Flagged Rules ─────────────────────
    left, right = st.columns([2, 1])

    SAR_SECTIONS = [
        ("introduction",        "✍️ Introduction"),
        ("customerProfile",     "✍️ Customer Profile"),
        ("transactionAnalysis", "✍️ Transaction Analysis"),
        ("suspiciousIndicators","⚠️ Suspicious Indicators"),
        ("conclusion",          "🛡️ Conclusion"),
    ]

    with left:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:12px;">
            <span style="font-size:0.8rem; color:var(--muted); background:var(--glow-accent);
                         border:1px solid rgba(59,158,255,0.2); border-radius:6px; padding:4px 10px;">
                ✏️ All sections are editable — your changes are saved automatically
            </span>
        </div>
        """, unsafe_allow_html=True)

        for key, title in SAR_SECTIONS:
            st.markdown(f'<div class="card"><div class="card-header">{title}</div></div>', unsafe_allow_html=True)
            edited_text = st.text_area(
                title,
                value=st.session_state.sar_narrative.get(key, ""),
                height=140,
                key=f"sar_{key}",
                label_visibility="collapsed",
            )
            st.session_state.sar_narrative[key] = edited_text

            save_key = f"save_section_{key}"
            saved_key = f"saved_flag_{key}"
            if st.button(f"💾 Save Changes — {title.split()[-1]}", key=save_key, use_container_width=False):
                original_text = st.session_state.get("original_narrative", {}).get(key, "")
                case_id = st.session_state.get("current_case_id", "UNKNOWN")
                if edited_text.strip() != original_text.strip():
                    log_human_edit(
                        customer_id=case_id,
                        section=key,
                        original_text=original_text,
                        edited_text=edited_text,
                        analyst=st.session_state.user_name,
                    )
                    st.session_state[saved_key] = True
                    st.success(f"Changes saved to audit trail for '{title.split()[-1]}' section.")
                else:
                    st.info("No changes detected — text matches the original AI draft.")

    with right:
        # Dynamic flagged rules from last analysis
        ana = st.session_state.last_analysis
        if ana:
            dyn_rules = []
            prob_pct = int(ana.get("prob", 0) * 100)
            if prob_pct > 0:
                dyn_rules.append({"rule": "ML Fraud Score",      "confidence": prob_pct,                          "description": f"XGBoost probability: {prob_pct}%"})
            for r in ana.get("reasons", []):
                dyn_rules.append({"rule": "Risk Signal",         "confidence": min(prob_pct + 5, 99),             "description": r})
            dyn_rules.append(    {"rule": "Context Score",       "confidence": min(abs(int(ana.get("context_score", 0))), 99), "description": f"Context engine score: {ana.get('context_score', 0)}"})
            display_rules = dyn_rules[:5]
        else:
            # No analysis yet — show a prompt instead of fake rules
            display_rules = []

        flagged_html = '<div class="card insight-premium" style="border:1px solid rgba(191,163,111,0.3);"><div class="card-header">✨ Why Was This Flagged?</div>'
        if display_rules:
            for r in display_rules:
                conf = max(1, min(r["confidence"], 99))
                flagged_html += f"""
                <div class="card" style="margin-bottom:12px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
                        <span style="font-size:0.85rem; font-weight:500;">{r['rule']}</span>
                        <span class="badge badge-status">{conf}%</span>
                    </div>
                    <div style="font-size:0.8rem; color:var(--muted);">{r['description']}</div>
                    <div class="conf-bar-track"><div class="conf-bar-fill" style="width:{conf}%;"></div></div>
                </div>"""
        else:
            flagged_html += '<div style="font-size:0.82rem; color:var(--muted); padding:12px;">Run Generate SAR to see why a transaction was flagged.</div>'
        flagged_html += '</div>'
        st.markdown(flagged_html, unsafe_allow_html=True)

        # Raw SAR text preview
        if ana.get("sar_text"):
            with st.expander("📄 Full SAR Text"):
                st.text(ana["sar_text"])

    # ── Download PDF (placed AFTER editor so edits are captured) ──
    st.markdown("---")
    ana_final = st.session_state.get("last_analysis", {})
    if ana_final:
        # Sync latest widget values into narrative dict
        narr_final = dict(st.session_state.get("sar_narrative", {}))
        for key, _ in SAR_SECTIONS:
            widget_key = f"sar_{key}"
            if widget_key in st.session_state:
                narr_final[key] = st.session_state[widget_key]

        dl_col, info_col = st.columns([1, 2])
        with dl_col:
            try:
                case_no = f"SAR-{datetime.now().strftime('%Y%m%d-%H%M')}"
                pdf_bytes = build_sar_pdf(
                    narrative=narr_final,
                    row=txn_data,
                    prob=ana_final.get("prob", 0),
                    case_number=case_no,
                )
                st.download_button(
                    label="📥 Download Edited SAR as PDF",
                    data=pdf_bytes,
                    file_name=f"{case_no}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                )
            except Exception as e:
                st.warning(f"PDF generation failed: {e}")
        with info_col:
            st.markdown(f"""
            <div class="card" style="padding:14px 18px;">
                <div style="font-size:0.8rem; color:var(--muted); margin-bottom:6px;">
                    The PDF will contain your <strong style="color:var(--text);">latest edited text</strong>
                    from all five sections above — not the original AI draft.
                    Edit any section, then click Download.
                </div>
                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                    <span class="badge badge-status">Introduction</span>
                    <span class="badge badge-status">Customer Profile</span>
                    <span class="badge badge-status">Transaction Analysis</span>
                    <span class="badge badge-status">Suspicious Indicators</span>
                    <span class="badge badge-status">Conclusion</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Run the model first (✨ Generate SAR), then edit the narrative sections and download the PDF.")


# ============================================================
# PAGE: AUDIT TRAIL  (live — no hardcoded data)
# ============================================================
def page_audit():
    st.markdown("# Audit Trail")
    st.markdown('<p class="subtitle">Full explainability — every decision, edit and approval recorded.</p>', unsafe_allow_html=True)

    all_logs = get_audit_logs()  # from audit_logs.json
    case_id  = st.session_state.get("current_case_id")
    ana      = st.session_state.get("last_analysis", {})

    # ── Case selector ─────────────────────────────────────────
    decision_logs = [e for e in all_logs if e.get("event") == "DECISION"]
    case_ids = list({e["customer_id"] for e in decision_logs})
    if case_ids:
        if case_id and case_id in case_ids:
            default_idx = case_ids.index(case_id)
        else:
            default_idx = len(case_ids) - 1
        selected_case = st.selectbox("View case:", case_ids, index=default_idx)
        case_trail = get_case_trail(selected_case)
        dec_entry  = next((e for e in case_trail if e["event"] == "DECISION"), None)
    else:
        st.info("No cases analysed yet. Go to **Generate SAR**, run the model, then return here.")
        return

    # ── Case summary banner ───────────────────────────────────
    if dec_entry:
        prob     = dec_entry.get("fraud_probability", 0)
        risk_pct = dec_entry.get("risk_score_pct", round(prob * 100, 1))
        decision = dec_entry.get("decision", "—")
        color    = "var(--risk-high)" if risk_pct >= 80 else ("var(--risk-med)" if risk_pct >= 60 else "var(--risk-low)")
        st.markdown(f"""
        <div class="card">
            <div class="card-header">📋 Case Summary</div>
            <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:20px;">
                <div><div class="metric-label">CASE ID</div><div style="font-weight:600; font-size:0.95rem; margin-top:4px;">{selected_case}</div></div>
                <div><div class="metric-label">RISK SCORE</div><div style="font-weight:800; font-size:1.3rem; color:{color}; margin-top:4px;">{risk_pct}%</div></div>
                <div><div class="metric-label">DECISION</div><div style="font-weight:700; font-size:0.95rem; margin-top:4px;">{decision}</div></div>
                <div><div class="metric-label">ANALYST</div><div style="font-weight:500; font-size:0.9rem; margin-top:4px;">{dec_entry.get('analyst','—')}</div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Signals triggered ─────────────────────────────────────
    if dec_entry and dec_entry.get("signals_triggered"):
        with st.expander("⚡ Signals Triggered", expanded=True):
            for sig in dec_entry["signals_triggered"]:
                pct = min(int(sig.get("value", 0) / max(sig.get("threshold", 1), 0.0001) * 100), 99)
                st.markdown(f"""
                <div style="display:flex; align-items:center; gap:16px; padding:12px 16px;
                            border:1px solid var(--border); border-radius:10px; margin-bottom:8px;">
                    <div style="flex:1;">
                        <div style="font-weight:600; font-size:0.87rem;">{sig['signal']}</div>
                        <div style="font-size:0.8rem; color:var(--muted); margin-top:3px;">{sig['detail']}</div>
                    </div>
                    <div style="text-align:right; min-width:80px;">
                        <div style="font-size:0.75rem; color:var(--muted);">value / threshold</div>
                        <div style="font-weight:700; color:var(--accent); font-size:0.9rem;">
                            {sig['value']} / {sig['threshold']}
                        </div>
                        <div class="conf-bar-track" style="width:80px; margin-top:4px;">
                            <div class="conf-bar-fill" style="width:{min(pct,100)}%;"></div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ── Feature importance ────────────────────────────────────
    top_feats = (dec_entry or {}).get("top_features") or ana.get("top_features", [])
    if top_feats:
        with st.expander("🧠 Top-10 Model Features (why this score?)", expanded=True):
            max_imp = max(f["importance"] for f in top_feats) or 1
            for f in top_feats:
                bar_w = int(f["importance"] / max_imp * 100)
                st.markdown(f"""
                <div style="display:flex; align-items:center; gap:12px; padding:8px 0;
                            border-bottom:1px solid var(--border);">
                    <div style="width:180px; font-size:0.82rem; font-weight:500; color:var(--text);">
                        {f['feature']}
                    </div>
                    <div style="flex:1;">
                        <div class="conf-bar-track">
                            <div class="conf-bar-fill" style="width:{bar_w}%;"></div>
                        </div>
                    </div>
                    <div style="width:60px; text-align:right; font-size:0.8rem; color:var(--muted);">
                        imp {f['importance']:.4f}
                    </div>
                    <div style="width:80px; text-align:right; font-size:0.8rem; color:var(--accent);">
                        val {f['value']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ── Transaction snapshot ──────────────────────────────────
    snap = (dec_entry or {}).get("txn_snapshot", {})
    if snap:
        with st.expander("📊 Transaction Snapshot at Decision Time"):
            rows = "".join(
                f"<tr><td style='color:var(--muted); padding:7px 12px;'>{k}</td>"
                f"<td style='font-weight:500; padding:7px 12px;'>{v}</td></tr>"
                for k, v in snap.items()
            )
            st.markdown(f"""
            <table class="styled-table"><thead><tr><th>Field</th><th>Value</th></tr></thead>
            <tbody>{rows}</tbody></table>
            """, unsafe_allow_html=True)

    # ── Timeline (built from real audit events) ───────────────
    timeline_html = '<div class="card"><div class="card-header">🕐 Audit Timeline</div><div class="timeline-line">'
    for entry in sorted(case_trail, key=lambda e: e.get("time", "")):
        event = entry.get("event", "")
        if event == "DECISION":
            icon, dot, label = "🤖", "timeline-dot-ai",    f"Decision — {entry.get('decision')} ({entry.get('risk_score_pct')}% risk)"
            detail = f"Model v{entry.get('model_version','?')} • {len(entry.get('signals_triggered',[]))} signals triggered • Analyst: {entry.get('analyst','system')}"
        elif event == "HUMAN_EDIT":
            icon, dot, label = "✏️", "timeline-dot-human", f"Narrative Edited — section: {entry.get('section','?')}"
            delta = entry.get("char_delta", 0)
            detail = f"By {entry.get('analyst','?')} • {'+' if delta >= 0 else ''}{delta} characters"
        elif event == "APPROVAL":
            icon, dot, label = "✅", "timeline-dot-human", "Filing Approved"
            detail = f"Approved by {entry.get('analyst','?')} • Decision: {entry.get('decision','?')}"
        else:
            icon, dot, label = "📌", "timeline-dot-ai", event
            detail = ""
        timeline_html += f"""
        <div class="timeline-entry">
            <div class="timeline-dot {dot}"></div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:3px;">
                <span style="font-size:0.87rem; font-weight:600;">{icon} {label}</span>
                <span style="font-size:0.73rem; color:var(--muted);">{entry.get('time','')[:19]}</span>
            </div>
            <div style="font-size:0.8rem; color:var(--muted);">{detail}</div>
        </div>"""
    timeline_html += '</div></div>'
    st.markdown(timeline_html, unsafe_allow_html=True)

    # ── Human vs AI diff (real edits) ────────────────────────
    edit_events = [e for e in case_trail if e.get("event") == "HUMAN_EDIT"]
    if edit_events:
        st.markdown('<div class="card"><div class="card-header">🔀 Human vs AI — Edit Comparison</div>', unsafe_allow_html=True)
        for edit in edit_events:
            section_label = edit.get("section", "unknown").replace("_", " ").title()
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"""
                <div class="diff-ai">
                    <div style="font-size:0.72rem; font-weight:700; color:var(--risk-high);
                                text-transform:uppercase; letter-spacing:0.05em; margin-bottom:10px;">
                        🤖 AI Draft — {section_label}
                    </div>
                    <div style="font-size:0.85rem; line-height:1.65;">{edit.get('original','')}</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                delta = edit.get("char_delta", 0)
                st.markdown(f"""
                <div class="diff-human">
                    <div style="font-size:0.72rem; font-weight:700; color:var(--risk-low);
                                text-transform:uppercase; letter-spacing:0.05em; margin-bottom:10px;">
                        👤 Analyst Edit — {section_label}
                    </div>
                    <div style="font-size:0.85rem; line-height:1.65;">{edit.get('edited','')}</div>
                    <div style="font-size:0.73rem; color:var(--muted); margin-top:10px;">
                        By {edit.get('analyst','?')} &nbsp;•&nbsp;
                        {'+' if delta >= 0 else ''}{delta} chars &nbsp;•&nbsp; {edit.get('time','')[:19]}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="card" style="border-left:3px solid var(--muted);"><div style="font-size:0.85rem; color:var(--muted);">No human edits recorded for this case yet. Edit sections in Generate SAR and click 💾 Save Draft.</div></div>', unsafe_allow_html=True)


# ============================================================
# PAGE: ANALYTICS
# ============================================================
def page_analytics():
    st.markdown("# Analytics")
    st.markdown('<p class="subtitle">Risk trends, case volumes, and typology distribution.</p>', unsafe_allow_html=True)

    monthly_risk_data, case_volume_data, typology_data = build_analytics_data()

    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="card"><div class="card-header">Risk Distribution by Month</div></div>', unsafe_allow_html=True)
        df = pd.DataFrame(monthly_risk_data)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df["month"], y=df["high"], name="High", marker_color="#EF4444"))
        fig.add_trace(go.Bar(x=df["month"], y=df["medium"], name="Medium", marker_color="#F59E0B"))
        fig.add_trace(go.Bar(x=df["month"], y=df["low"], name="Low", marker_color="#22C55E"))
        fig.update_layout(barmode="group", height=300, margin=dict(l=0,r=0,t=10,b=0),
                          plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Inter", size=12), legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="card"><div class="card-header">Cases & SAR Filings Over Time</div></div>', unsafe_allow_html=True)
        df = pd.DataFrame(case_volume_data)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["month"], y=df["cases"], mode="lines+markers", name="Cases", line=dict(color="#2E90FA", width=2)))
        fig.add_trace(go.Scatter(x=df["month"], y=df["sars"], mode="lines+markers", name="SARs Filed", line=dict(color="#BFA36F", width=2)))
        fig.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0),
                          plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Inter", size=12), legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="card"><div class="card-header">Typology Distribution</div></div>', unsafe_allow_html=True)
    df = pd.DataFrame(typology_data)
    colors = ["#EF4444", "#F59E0B", "#14B8A6", "#2E90FA", "#BFA36F", "#94A3B8"]
    fig = px.pie(df, values="value", names="name", color_discrete_sequence=colors, hole=0)
    fig.update_layout(height=350, margin=dict(l=0,r=0,t=10,b=0),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter", size=12))
    st.plotly_chart(fig, use_container_width=True)


# ============================================================
# PAGE: SETTINGS
# ============================================================
def page_settings():
    st.markdown("# Settings")
    st.markdown('<p class="subtitle">Manage your account and preferences.</p>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="card"><div class="card-header">👤 Profile</div>', unsafe_allow_html=True)
        st.session_state.user_name = st.text_input("Full Name", value=st.session_state.user_name)
        st.session_state.user_role = st.selectbox(
            "Role", ["analyst", "compliance_officer", "regulator"],
            index=["analyst", "compliance_officer", "regulator"].index(st.session_state.user_role),
            format_func=lambda x: x.replace("_", " ").title()
        )
        if st.button("Save Profile", type="primary"):
            st.success("Profile saved!")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="card"><div class="card-header">🎨 Appearance & Preferences</div>', unsafe_allow_html=True)

        dark_on = st.toggle(
            "Dark Mode",
            value=st.session_state.dark_mode,
            help="Switch between light and dark theme"
        )
        if dark_on != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_on
            st.rerun()

        st.toggle("Email Notifications", value=True,  help="Receive alerts via email")
        st.toggle("Auto-generate SAR Drafts", value=True, help="AI generates drafts for high-risk cases")
        st.markdown('</div>', unsafe_allow_html=True)

    # Theme preview
    mode_label = "🌙 Dark Mode" if st.session_state.dark_mode else "☀️ Light Mode"
    accent = "#3B9EFF" if st.session_state.dark_mode else "#2563EB"
    bg     = "#1A1F2E"  if st.session_state.dark_mode else "#FFFFFF"
    txt    = "#E8EDF5"  if st.session_state.dark_mode else "#0F172A"
    st.markdown(f"""
    <div class="card" style="background:{bg}; border-color:{'#2A3040' if st.session_state.dark_mode else '#E2E8F0'};">
        <div class="card-header" style="color:{txt};">{mode_label} Preview</div>
        <div style="display:flex; gap:12px; flex-wrap:wrap;">
            <div style="background:{accent}; color:#fff; padding:6px 16px; border-radius:8px; font-size:0.8rem; font-weight:600;">Primary Button</div>
            <span style="background:rgba(220,38,38,0.12); color:#F87171; border:1px solid rgba(220,38,38,0.25); padding:3px 11px; border-radius:999px; font-size:0.72rem; font-weight:700;">HIGH</span>
            <span style="background:rgba(217,119,6,0.12); color:#FBB040; border:1px solid rgba(217,119,6,0.25); padding:3px 11px; border-radius:999px; font-size:0.72rem; font-weight:700;">MEDIUM</span>
            <span style="background:rgba(22,163,74,0.12); color:#4ADE80; border:1px solid rgba(22,163,74,0.25); padding:3px 11px; border-radius:999px; font-size:0.72rem; font-weight:700;">LOW</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# ROUTER
# ============================================================
page = st.session_state.page

if page == "Dashboard":
    page_dashboard()
elif page == "Cases":
    page_cases()
elif page == "Case Detail":
    page_case_detail()
elif page == "Alerts":
    page_alerts()
elif page == "Reports":
    page_reports()
elif page == "Report Detail":
    page_report_detail()
elif page == "Generate SAR":
    page_generate_sar()
elif page == "Audit Trail":
    page_audit()
elif page == "Analytics":
    page_analytics()
elif page == "Settings":
    page_settings()
