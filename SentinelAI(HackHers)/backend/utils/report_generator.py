import random
from io import BytesIO
from datetime import datetime


# ============================================
# PDF REPORT GENERATOR
# ============================================

def build_sar_pdf(narrative: dict, row: dict, prob: float, case_number: str = "") -> bytes:
    """
    Builds a formatted SAR PDF from the narrative dict and transaction row.
    Returns raw bytes suitable for st.download_button.
    """
    from fpdf import FPDF

    NAVY   = (10,  37,  64)
    WHITE  = (255, 255, 255)
    LIGHT  = (247, 245, 242)
    RED    = (239,  68,  68)
    AMBER  = (245, 158,  11)
    GREEN  = (34,  197,  94)
    MUTED  = (107, 122, 141)
    BORDER = (232, 228, 223)

    risk_pct = round(prob * 100, 1)
    if risk_pct >= 80:
        risk_color = RED
        decision   = "AUTO SAR"
    elif risk_pct >= 60:
        risk_color = AMBER
        decision   = "HUMAN REVIEW"
    else:
        risk_color = GREEN
        decision   = "SAFE"

    case_no    = case_number or f"SAR-{datetime.now().strftime('%Y-%m%d-%H%M')}"
    generated  = datetime.now().strftime("%B %d, %Y  %H:%M")
    amt        = row.get("amount", row.get("amount_ngn", 0))

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # ── Header bar ────────────────────────────────────────────
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 28, style="F")
    pdf.set_text_color(*WHITE)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(12, 8)
    pdf.cell(0, 8, "SentinelAI  |  AML Compliance", ln=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(12, 17)
    pdf.cell(0, 5, "Suspicious Activity Report", ln=True)
    pdf.set_text_color(*MUTED)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_xy(140, 10)
    pdf.cell(0, 5, f"Generated: {generated}", ln=True)
    pdf.set_xy(140, 16)
    pdf.cell(0, 5, f"Case: {case_no}", ln=True)
    pdf.ln(14)

    # ── Risk score banner ─────────────────────────────────────
    pdf.set_fill_color(*LIGHT)
    pdf.rect(10, pdf.get_y(), 190, 22, style="F")
    pdf.set_xy(14, pdf.get_y() + 4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*NAVY)
    pdf.cell(50, 6, "RISK SCORE", ln=False)
    pdf.cell(50, 6, "DECISION", ln=False)
    pdf.cell(50, 6, "AMOUNT", ln=False)
    pdf.cell(40, 6, "VELOCITY", ln=True)
    pdf.set_xy(14, pdf.get_y())
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*risk_color)
    pdf.cell(50, 8, f"{risk_pct}%", ln=False)
    pdf.set_text_color(*NAVY)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(50, 8, decision, ln=False)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(50, 8, f"N{amt:,.0f}", ln=False)
    pdf.cell(40, 8, str(row.get("velocity_score", "—")), ln=True)
    pdf.ln(8)

    # ── Helper: section header ────────────────────────────────
    def section(title: str):
        pdf.set_fill_color(*NAVY)
        pdf.set_text_color(*WHITE)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 7, f"  {title}", ln=True, fill=True)
        pdf.set_text_color(*NAVY)
        pdf.ln(2)

    def body(text: str):
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        # Replace unicode that core fonts can't handle
        safe = text.encode("latin-1", errors="replace").decode("latin-1")
        pdf.multi_cell(0, 6, safe)
        pdf.ln(4)

    def kv_table(pairs: list):
        pdf.set_font("Helvetica", "", 9)
        col_w = 90
        for i, (k, v) in enumerate(pairs):
            fill = i % 2 == 0
            pdf.set_fill_color(*LIGHT) if fill else pdf.set_fill_color(*WHITE)
            pdf.set_text_color(*MUTED)
            pdf.cell(col_w, 6, f"  {k}", border=0, fill=fill, ln=False)
            pdf.set_text_color(*NAVY)
            pdf.cell(col_w, 6, str(v), border=0, fill=fill, ln=True)
        pdf.ln(4)

    # ── Narrative sections ────────────────────────────────────
    sections_map = [
        ("INTRODUCTION",          "introduction"),
        ("CUSTOMER PROFILE",      "customerProfile"),
        ("TRANSACTION ANALYSIS",  "transactionAnalysis"),
        ("SUSPICIOUS INDICATORS", "suspiciousIndicators"),
        ("CONCLUSION",            "conclusion"),
    ]
    for title, key in sections_map:
        text = narrative.get(key, "")
        if text:
            section(title)
            body(text)

    # ── Transaction data table ────────────────────────────────
    section("TRANSACTION DATA")
    kv_table([
        ("Amount",            f"N{amt:,.2f}"),
        ("Velocity Score",    row.get("velocity_score", "—")),
        ("Txn Frequency",     row.get("txn_freq", "—")),
        ("Foreign Txn Count", row.get("foreign_txn", "—")),
        ("Layering Score",    row.get("layering_score", "—")),
        ("Smurfing Score",    row.get("smurfing_score", "—")),
        ("Offshore Score",    row.get("offshore_score", "—")),
        ("Burst Score",       row.get("burst_score", "—")),
        ("Crypto Flag",       "Yes" if row.get("crypto_flag") else "No"),
        ("Night Transaction", "Yes" if row.get("is_night") else "No"),
        ("Weekend",           "Yes" if row.get("is_weekend") else "No"),
        ("Fraud Probability", f"{risk_pct}%"),
    ])

    # ── Footer ────────────────────────────────────────────────
    pdf.set_y(-18)
    pdf.set_draw_color(*BORDER)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*MUTED)
    pdf.cell(0, 8, f"SentinelAI AML Compliance Platform  |  {case_no}  |  CONFIDENTIAL", align="C")

    return bytes(pdf.output())

# ============================================
# 🔥 DYNAMIC REASONS ENGINE
# ============================================

def generate_dynamic_reasons(row, prob):

    reasons = []

    amt = row.get("amount", row.get("amount_ngn", 0))
    if amt > 1000000:
        reasons.append("Transaction amount significantly higher than customer's usual pattern")

    if row.get("velocity_score", 0) > 5:
        reasons.append("High transaction velocity indicating rapid fund movement")

    if row.get("layering_score", 0) > 0.5:
        reasons.append("Layering pattern detected — funds moved through multiple accounts")

    if row.get("behavior_deviation", 0) > 1.5:
        reasons.append("Spending behavior deviates from historical customer profile")

    if row.get("txn_freq", 0) > 30:
        reasons.append("Multiple transactions observed within a short time window")

    if row.get("is_night", row.get("is_night_txn", 0)) == 1:
        reasons.append("Transaction occurred during unusual hours")

    if row.get("crypto_flag", 0) == 1:
        reasons.append("Crypto involvement detected — high anonymity risk")

    if row.get("smurfing_score", 0) > 0.5:
        reasons.append("Smurfing/structuring pattern — amounts split to avoid thresholds")

    if row.get("offshore_score", 0) > 0.5:
        reasons.append("Offshore transaction routing detected")

    if row.get("burst_score", 0) > 0.5:
        reasons.append("Burst transaction pattern — sudden spike in activity")

    if prob > 0.8:
        reasons.append("Extremely high fraud probability score")

    if not reasons:
        reasons.append("Multiple moderate risk indicators detected")

    return reasons


# ============================================
# 🔥 RANDOM RECOMMENDATION ENGINE
# ============================================

def generate_recommendation():

    actions = [
        "Immediate investigation required",
        "Escalate case to compliance team",
        "Temporarily restrict account activity",
        "Monitor account for further suspicious behavior",
        "Verify transaction with customer"
    ]

    return random.sample(actions, 2)


# ============================================
# 🔥 MAIN SAR REPORT GENERATOR
# ============================================

def generate_sar_report(row, prob):

    from datetime import datetime

    amt          = row.get("amount", row.get("amount_ngn", 0))
    risk_pct     = round(prob * 100, 1)
    risk_level   = "HIGH RISK" if prob > 0.8 else ("MEDIUM RISK" if prob > 0.6 else "LOW RISK")
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Derive readable labels from one-hot fields
    channel = next((c for c in ["ATM","Branch","Mobile","Online","POS"] if row.get(f"channel_{c}",0)==1), "Unknown")
    occ     = next((o for o in ["Business","Employee","Politician","Retiree","Student","Unemployed"] if row.get(f"occupation_{o}",0)==1), "Unknown")
    cpty    = next((c for c in ["Shell","Wallet","Unknown","Merchant","Family","Hospital"] if row.get(f"counterparty_{c}",0)==1), "Unknown")
    country = next((c for c in ["NG","US","GB","CN","AE","Other"] if row.get(f"country_{c}",0)==1), "Domestic")

    reasons      = generate_dynamic_reasons(row, prob)
    reason_text  = "\n".join([f"  - {r}" for r in reasons])
    actions      = generate_recommendation()
    action_text  = "\n".join([f"  → {a}" for a in actions])

    vel     = row.get("velocity_score", 0)
    freq    = row.get("txn_freq", 0)
    dev     = round(row.get("behavior_deviation", 0), 3)
    layer   = round(row.get("layering_score", 0), 3)
    smurf   = round(row.get("smurfing_score", 0), 3)
    offshr  = round(row.get("offshore_score", 0), 3)
    burst   = round(row.get("burst_score", 0), 3)
    net_r   = round(row.get("network_risk", 0), 1)
    cpty_r  = row.get("counterparty_risk", 0)
    sal_r   = round(row.get("salary_vs_amount", 0), 2)
    foreign = row.get("foreign_txn", 0)
    crypto  = "Yes" if row.get("crypto_flag", 0) else "No"
    night   = "Yes" if row.get("is_night", row.get("is_night_txn", 0)) else "No"
    wknd    = "Yes" if row.get("is_weekend", 0) else "No"
    p_risk  = round(row.get("persona_fraud_risk", 0), 3)
    l_risk  = round(row.get("location_fraud_risk", 0), 3)

    report = f"""
=====================================================
  SUSPICIOUS ACTIVITY REPORT (SAR)
  Generated: {generated_at}
=====================================================

RISK CLASSIFICATION: {risk_level}
Fraud Probability Score: {risk_pct}%

-----------------------------------------------------
TRANSACTION OVERVIEW
-----------------------------------------------------
  Amount (NGN)        : {amt:,.2f}
  Channel             : {channel}
  Counterparty Type   : {cpty}
  Counterparty Risk   : {cpty_r}
  Country             : {country}
  Occupation Segment  : {occ}
  Salary vs Amount    : {sal_r}x
  Night Transaction   : {night}
  Weekend             : {wknd}
  Crypto Involved     : {crypto}

-----------------------------------------------------
BEHAVIORAL INDICATORS
-----------------------------------------------------
  Velocity Score      : {vel}
  Txn Frequency (30d) : {freq}
  Behavior Deviation  : {dev}x above baseline
  Foreign Txn Count   : {foreign}
  Persona Fraud Risk  : {p_risk}
  Location Fraud Risk : {l_risk}

-----------------------------------------------------
PATTERN SCORES  (threshold: 0.5 for all)
-----------------------------------------------------
  Layering Score      : {layer}
  Smurfing Score      : {smurf}
  Offshore Score      : {offshr}
  Burst Score         : {burst}
  Network Risk        : {net_r}

-----------------------------------------------------
RISK INDICATORS TRIGGERED
-----------------------------------------------------
{reason_text}

-----------------------------------------------------
RECOMMENDED ACTIONS
-----------------------------------------------------
{action_text}

-----------------------------------------------------
CONCLUSION
-----------------------------------------------------
  This transaction presents a {risk_level} profile with a fraud probability of
  {risk_pct}%. The indicators above should be evaluated by a compliance analyst
  in accordance with the institution's AML/CFT obligations.
=====================================================
"""

    return report

def generate_summary_report(row, prob):

    reasons = []
    amt = row.get("amount", row.get("amount_ngn", 0))

    if amt > 1000000:
        reasons.append("high amount")

    if row.get("velocity_score", 0) > 5:
        reasons.append("high velocity")

    if row.get("layering_score", 0) > 0.5:
        reasons.append("layering detected")

    if row.get("behavior_deviation", 0) > 1:
        reasons.append("unusual spending")

    if not reasons:
        reasons.append("moderate risk")

    return {
        "summary": f"Suspicious: {', '.join(reasons)}",
        "risk_score": float(round(prob, 2)),
        "action": "Investigate" if prob > 0.7 else "Monitor"
    }