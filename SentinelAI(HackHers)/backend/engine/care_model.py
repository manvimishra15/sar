# ============================================
# Context-Aware Risk & Intelligence Engine
# ============================================

# This file contains:
# - Context analysis
# - Emergency vs Fraud detection
# - Counterparty scoring
# - Network risk
# - Multi-signal decision
# - Intent inference
# - Typology classification


# --------------------------------------------
# Counterparty Risk Mapping
# --------------------------------------------

COUNTERPARTY_RISK = {
    "Hospital": 0,
    "Family": 10,
    "Merchant": 20,
    "Wallet": 40,
    "Shell": 60,
    "Unknown": 70
}


# --------------------------------------------
# Context Analysis
# --------------------------------------------

def analyze_context(row):

    score = 0
    reasons = []

    # Income comparison
    if row["salary_vs_amount"] > 3:
        score += 20
        reasons.append("Amount exceeds income")

    # Behavior deviation
    if row["behavior_deviation"] > 1.5:
        score += 15
        reasons.append("Abnormal spending")

    # Emergency pattern
    if row["emergency_pattern"] == 1:
        score -= 15
        reasons.append("Emergency transaction")

    # Repeat spike (fraud pattern)
    if row["repeat_spike_pattern"] == 1:
        score += 20
        reasons.append("Repeated spike pattern")

    # Counterparty risk
    if row["counterparty_risk"] > 40:
        score += 20
        reasons.append("High-risk counterparty")

    # Network risk
    if row["network_risk"] > 200:
        score += 15
        reasons.append("Network/mule activity")

    return score, reasons


# --------------------------------------------
# Multi-Signal Decision Rule
# --------------------------------------------

def multi_signal_decision(prob, row):

    triggered = []

    # ML signal
    if prob >= 0.6:
        triggered.append({
            "signal": "ML Fraud Score",
            "value": round(prob, 4),
            "threshold": 0.6,
            "detail": f"Model probability {round(prob*100,1)}% exceeds 60% alert threshold"
        })

    # Context signal
    if row.get("behavior_deviation", 0) > 1.5:
        triggered.append({
            "signal": "Behaviour Deviation",
            "value": round(row.get("behavior_deviation", 0), 3),
            "threshold": 1.5,
            "detail": f"Spending deviation {round(row.get('behavior_deviation',0),2)}x above historical baseline"
        })

    # Counterparty signal
    if row.get("counterparty_risk", 0) > 50:
        triggered.append({
            "signal": "High-Risk Counterparty",
            "value": row.get("counterparty_risk", 0),
            "threshold": 50,
            "detail": f"Counterparty risk score {row.get('counterparty_risk',0)} (Shell/Unknown entity)"
        })

    # Network signal
    if row.get("network_risk", 0) > 200:
        triggered.append({
            "signal": "Network / Mule Activity",
            "value": round(row.get("network_risk", 0), 1),
            "threshold": 200,
            "detail": f"Network risk score {round(row.get('network_risk',0),1)} suggests coordinated activity"
        })

    # Velocity signal
    if row.get("txn_freq", 0) > 30:
        triggered.append({
            "signal": "Transaction Velocity",
            "value": row.get("txn_freq", 0),
            "threshold": 30,
            "detail": f"{row.get('txn_freq',0)} transactions in 30 days exceeds velocity threshold"
        })

    signal_count = len(triggered)

    if signal_count >= 3:
        return "AUTO_SAR", triggered

    elif signal_count == 2:
        return "HUMAN_REVIEW", triggered

    else:
        return "NO_ACTION", triggered


# --------------------------------------------
# Intent Inference Layer
# --------------------------------------------

def infer_intent(row, prob):

    # Primary orchestrator
    if row["network_risk"] > 300 and row["counterparty_risk"] > 60:
        return "Primary Orchestrator"

    # Money mule
    if row["foreign_txn"] > 8 and row["counterparty_risk"] > 40:
        return "Money Mule"

    # Active fraudster
    if prob > 0.7:
        return "Active Fraudster"

    # Victim (emergency)
    if row["emergency_pattern"] == 1:
        return "Victim"

    # Negligent user
    return "Negligent"


# --------------------------------------------
# Typology Classification
# --------------------------------------------

def classify_typology(row):

    if row["network_risk"] > 300:
        return "Money Laundering"

    if row["crypto_flag"] == 1:
        return "Crypto Fraud"

    if row["smurfing_score"] > 0.5:
        return "Structuring (Smurfing)"

    if row["foreign_txn"] > 15:
        return "Cross-Border Laundering"

    return "General Financial Fraud"
