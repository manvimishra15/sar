import json
import os
from datetime import datetime

import joblib
import numpy as np

from audit.audit_log import log_decision
from engine.care_model import (
    analyze_context,
    classify_typology,
    infer_intent,
    multi_signal_decision,
)
from utils.report_generator import generate_dynamic_reasons, generate_sar_report, generate_summary_report

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "saved_model")
MODEL_PATH = os.path.join(MODEL_DIR, "fraud_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
AUDIT_LOG_PATH = os.path.join(BASE_DIR, "audit_logs.json")

print(f"[model_service] BASE_DIR resolved to: {BASE_DIR}")
print(f"[model_service] MODEL_PATH resolved to: {MODEL_PATH}")
print(f"[model_service] SCALER_PATH resolved to: {SCALER_PATH}")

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

COUNTERPARTY_RISK = {
    "Family": 10,
    "Hospital": 0,
    "Merchant": 20,
    "Shell": 60,
    "Unknown": 70,
    "Wallet": 40,
}

DEFAULT_VALUES = {
    "amount": 0.0,
    "foreign_txn": 0.0,
    "crypto_ratio": 0.0,
    "salary": 0.0,
    "txn_freq": 0.0,
    "salary_vs_amount": 0.0,
    "foreign_ratio": 0.0,
    "high_amount_flag": 0,
    "crypto_flag": 0,
    "velocity_score": 0.0,
    "layering_score": 0.0,
    "round_amount": 0.0,
    "smurfing_score": 0.0,
    "offshore_score": 0.0,
    "behavior_deviation": 0.0,
    "is_night": 0,
    "night_ratio": 0.0,
    "is_weekend": 0,
    "burst_score": 0.0,
    "same_amount_ratio": 0.0,
    "new_country_flag": 0,
    "rolling_24h_amount": 0.0,
    "velocity_amount_ratio": 0.0,
    "unique_hours": 0.0,
    "time_diversity": 0.0,
    "time_ts": 0.0,
    "user_avg_amount": 0.0,
    "historical_max": 0.0,
    "beyond_historical": 0,
    "occupation_Business": 0,
    "occupation_Employee": 0,
    "occupation_Freelancer": 0,
    "channel_Card": 0,
    "channel_Crypto": 0,
    "channel_UPI": 0,
    "channel_Wire": 0,
    "country_India": 0,
    "country_Singapore": 0,
    "country_UAE": 0,
    "country_UK": 0,
    "country_USA": 0,
    "counterparty_Family": 0,
    "counterparty_Hospital": 0,
    "counterparty_Merchant": 0,
    "counterparty_Shell": 0,
    "counterparty_Unknown": 0,
    "counterparty_Wallet": 0,
    "amount_ngn": 0.0,
    "txn_count_last_1h": 0,
    "txn_count_last_24h": 0,
    "geo_anomaly_score": 0.0,
    "spending_deviation_score": 0.0,
    "merchant_fraud_rate": 0.0,
    "channel_risk_score": 0.0,
    "location_fraud_risk": 0.0,
    "persona_fraud_risk": 0.0,
    "is_device_shared": 0,
    "is_ip_shared": 0,
    "is_night_txn": 0,
    "counterparty_risk": 0,
    "network_risk": 0.0,
    "emergency_pattern": 0,
    "repeat_spike_pattern": 0,
}


def _to_python(value):
    if isinstance(value, dict):
        return {str(k): _to_python(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_python(v) for v in value]
    if isinstance(value, tuple):
        return [_to_python(v) for v in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def _load_artifact(path):
    if not os.path.exists(path):
        print(f"[model_service] Missing artifact: {path}")
        return None
    try:
        print(f"[model_service] Loading artifact: {path}")
        return joblib.load(path)
    except Exception as exc:
        print(f"[model_service] Failed to load {path}: {exc}")
        return None


model = _load_artifact(MODEL_PATH)
scaler = _load_artifact(SCALER_PATH)


def _safe_float(value, default=0.0):
    try:
        if value is None or value == "":
            return float(default)
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _safe_int(value, default=0):
    try:
        if value is None or value == "":
            return int(default)
        return int(value)
    except (TypeError, ValueError):
        return int(default)


def _normalize_input(data: dict) -> dict:
    normalized = dict(DEFAULT_VALUES)
    normalized.update(data or {})

    amount = _safe_float(normalized.get("amount", normalized.get("amount_ngn", 0.0)))
    normalized["amount"] = amount
    normalized["amount_ngn"] = _safe_float(normalized.get("amount_ngn", amount))

    normalized["txn_freq"] = _safe_float(
        normalized.get("txn_freq", normalized.get("txn_count_last_24h", normalized.get("txn_count_last_1h", 0)))
    )
    normalized["behavior_deviation"] = _safe_float(
        normalized.get("behavior_deviation", normalized.get("spending_deviation_score", 0.0))
    )
    normalized["location_fraud_risk"] = _safe_float(
        normalized.get("location_fraud_risk", normalized.get("geo_anomaly_score", 0.0))
    )
    normalized["is_night"] = _safe_int(normalized.get("is_night", normalized.get("is_night_txn", 0)))
    normalized["is_night_txn"] = normalized["is_night"]
    normalized["is_weekend"] = _safe_int(normalized.get("is_weekend", 0))
    normalized["velocity_score"] = _safe_float(normalized.get("velocity_score", 0.0))
    normalized["foreign_txn"] = _safe_float(normalized.get("foreign_txn", 0.0))
    normalized["network_risk"] = _safe_float(normalized.get("network_risk", 0.0))
    normalized["salary"] = _safe_float(normalized.get("salary", 0.0))
    normalized["user_avg_amount"] = _safe_float(normalized.get("user_avg_amount", 0.0))
    normalized["historical_max"] = _safe_float(normalized.get("historical_max", 0.0))

    if not normalized.get("salary_vs_amount") and normalized["salary"] > 0:
        normalized["salary_vs_amount"] = round(amount / normalized["salary"], 4)
    else:
        normalized["salary_vs_amount"] = _safe_float(normalized.get("salary_vs_amount", 0.0))

    normalized["high_amount_flag"] = _safe_int(
        normalized.get("high_amount_flag", 1 if amount >= 1000000 else 0)
    )

    if not normalized.get("velocity_amount_ratio") and amount > 0:
        normalized["velocity_amount_ratio"] = round(normalized["velocity_score"] / amount, 8)
    else:
        normalized["velocity_amount_ratio"] = _safe_float(normalized.get("velocity_amount_ratio", 0.0))

    if not normalized.get("beyond_historical") and normalized["historical_max"] > 0:
        normalized["beyond_historical"] = _safe_int(amount > normalized["historical_max"])
    else:
        normalized["beyond_historical"] = _safe_int(normalized.get("beyond_historical", 0))

    if not normalized.get("counterparty_risk"):
        for name, risk in COUNTERPARTY_RISK.items():
            if _safe_int(normalized.get(f"counterparty_{name}", 0)) == 1:
                normalized["counterparty_risk"] = risk
                break
    normalized["counterparty_risk"] = _safe_int(normalized.get("counterparty_risk", 0))

    for key in FEATURES:
        if key in {"high_amount_flag", "crypto_flag", "is_night", "is_weekend", "new_country_flag", "beyond_historical"}:
            normalized[key] = _safe_int(normalized.get(key, 0))
        else:
            normalized[key] = _safe_float(normalized.get(key, 0.0))

    return normalized


def classify_case(prob, data=None):
    if prob >= 0.85:
        return "AUTO_SAR"
    if prob >= 0.60:
        return "HUMAN_REVIEW"
    return "SAFE"


def _build_top_features(data):
    if model is None or not hasattr(model, "feature_importances_"):
        return []

    try:
        pairs = sorted(zip(FEATURES, model.feature_importances_), key=lambda item: item[1], reverse=True)
        return [
            {
                "feature": feature,
                "importance": round(float(importance), 4),
                "value": round(float(data.get(feature, 0.0)), 4),
            }
            for feature, importance in pairs[:10]
        ]
    except Exception as exc:
        print(f"[model_service] Failed to compute top features: {exc}")
        return []


def _fallback_prediction(data, reason):
    normalized = _normalize_input(data)
    fallback_signals = [{
        "signal": "Model Unavailable",
        "value": 0.0,
        "threshold": 0.0,
        "detail": reason,
    }]
    fallback_summary = {
        "summary": "Prediction completed in fallback mode because the ML model is unavailable.",
        "risk_score": 0.0,
        "action": "Review model deployment",
    }

    return _to_python({
        "case_id": f"TXN-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "risk_score": 0.0,
        "decision": "SAFE",
        "signals": fallback_signals,
        "sar_summary": fallback_summary,
        "sar_text": "",
        "context_score": 0,
        "context_reasons": [],
        "reasons": [reason],
        "intent": "Unknown",
        "typology": "Unavailable",
        "top_features": [],
        "model_status": "unavailable",
        "input_snapshot": {k: normalized.get(k) for k in ("amount", "velocity_score", "txn_freq", "behavior_deviation")},
    })


def predict_transaction(data: dict):
    normalized = _normalize_input(data)

    if model is None or scaler is None:
        missing = []
        if model is None:
            missing.append("fraud_model.pkl")
        if scaler is None:
            missing.append("scaler.pkl")
        reason = f"Required model artifact(s) unavailable: {', '.join(missing)}"
        return _fallback_prediction(normalized, reason)

    case_id = str(data.get("case_id") or data.get("customer_id") or f"TXN-{datetime.now().strftime('%Y%m%d-%H%M%S')}")

    try:
        values = [normalized.get(feature, 0.0) for feature in FEATURES]
        features_array = np.array(values, dtype=float).reshape(1, -1)
        scaled_features = scaler.transform(features_array)
        probability = float(model.predict_proba(scaled_features)[0][1])

        decision, signals = multi_signal_decision(probability, normalized)
        context_score, context_reasons = analyze_context(normalized)
        reasons = generate_dynamic_reasons(normalized, probability)
        intent = infer_intent(normalized, probability)
        typology = classify_typology(normalized)
        sar_summary = generate_summary_report(normalized, probability)

        try:
            sar_text = generate_sar_report(normalized, probability)
        except Exception as exc:
            print(f"[model_service] SAR report generation failed: {exc}")
            sar_text = ""

        top_features = _build_top_features(normalized)

        result = {
            "case_id": case_id,
            "risk_score": round(probability * 100, 2),
            "decision": decision or classify_case(probability, normalized),
            "signals": signals,
            "sar_summary": sar_summary,
            "sar_text": sar_text,
            "context_score": int(context_score),
            "context_reasons": context_reasons,
            "reasons": reasons,
            "intent": intent,
            "typology": typology,
            "top_features": top_features,
            "model_status": "loaded",
            "input_snapshot": {
                "amount": normalized.get("amount"),
                "velocity_score": normalized.get("velocity_score"),
                "txn_freq": normalized.get("txn_freq"),
                "behavior_deviation": normalized.get("behavior_deviation"),
                "layering_score": normalized.get("layering_score"),
                "smurfing_score": normalized.get("smurfing_score"),
                "offshore_score": normalized.get("offshore_score"),
            },
        }

        try:
            log_decision(
                customer_id=case_id,
                prob=probability,
                decision=result["decision"],
                signals=signals,
                reasons=reasons,
                analyst="system",
                top_features=top_features,
                txn_snapshot=result["input_snapshot"],
            )
        except Exception as exc:
            print(f"[model_service] Audit logging failed: {exc}")

        return _to_python(result)
    except Exception as exc:
        print(f"[model_service] Prediction pipeline failed: {exc}")
        return _fallback_prediction(normalized, f"Prediction pipeline failed: {exc}")


def _load_audit_logs():
    try:
        with open(AUDIT_LOG_PATH, "r", encoding="utf-8") as file:
            payload = json.load(file)
            return payload if isinstance(payload, list) else []
    except Exception as exc:
        print(f"[model_service] Failed to read audit log: {exc}")
        return []


def _normalize_logs(logs):
    normalized_logs = []
    for entry in logs:
        if not isinstance(entry, dict):
            continue
        row = dict(entry)
        if "event" not in row and "fraud_probability" in row:
            row["event"] = "DECISION"
        normalized_logs.append(row)
    return normalized_logs


def get_cases():
    logs = _normalize_logs(_load_audit_logs())
    cases = []

    for entry in logs:
        if entry.get("event") != "DECISION":
            continue

        risk_pct = _safe_float(entry.get("risk_score_pct", _safe_float(entry.get("fraud_probability", 0.0)) * 100))
        decision = entry.get("decision", "SAFE")
        snapshot = entry.get("txn_snapshot", {}) if isinstance(entry.get("txn_snapshot", {}), dict) else {}
        reasons = entry.get("reasons", [])
        if not isinstance(reasons, list):
            reasons = [str(reasons)]

        cases.append({
            "id": str(entry.get("customer_id", "")),
            "caseNumber": str(entry.get("customer_id", "")),
            "customerId": str(entry.get("customer_id", "")),
            "status": "escalated" if decision == "AUTO_SAR" else ("under_review" if decision == "HUMAN_REVIEW" else "closed"),
            "riskLevel": "high" if risk_pct >= 70 else ("medium" if risk_pct >= 40 else "low"),
            "riskScore": round(risk_pct, 2),
            "decision": decision,
            "createdAt": str(entry.get("time", "")),
            "updatedAt": str(entry.get("time", "")),
            "totalAmount": round(_safe_float(snapshot.get("amount", snapshot.get("amount_ngn", 0.0))), 2),
            "transactionCount": _safe_int(snapshot.get("txn_freq", 1), 1),
            "summary": " | ".join(reasons)[:250] if reasons else "Automated risk assessment.",
        })

    cases.sort(key=lambda item: item.get("createdAt", ""), reverse=True)
    return _to_python(cases)


def get_alerts():
    logs = _normalize_logs(_load_audit_logs())
    alerts = []

    for entry in logs:
        if entry.get("event") != "DECISION":
            continue

        signals = entry.get("signals_triggered", [])
        if not isinstance(signals, list):
            signals = []

        if not signals:
            continue

        risk_pct = _safe_float(entry.get("risk_score_pct", _safe_float(entry.get("fraud_probability", 0.0)) * 100))
        severity = "critical" if risk_pct >= 80 else ("high" if risk_pct >= 60 else ("medium" if risk_pct >= 40 else "low"))
        decision = str(entry.get("decision", "SAFE"))

        for signal in signals:
            if not isinstance(signal, dict):
                continue
            signal_name = str(signal.get("signal", "Unknown Signal"))
            alerts.append({
                "id": f"{entry.get('customer_id', 'unknown')}_{signal_name.replace(' ', '_')}",
                "caseId": str(entry.get("customer_id", "")),
                "severity": severity,
                "type": signal_name,
                "description": str(signal.get("detail", "")),
                "decision": decision,
                "createdAt": str(entry.get("time", "")),
            })

    alerts.sort(key=lambda item: item.get("createdAt", ""), reverse=True)
    return _to_python(alerts)
