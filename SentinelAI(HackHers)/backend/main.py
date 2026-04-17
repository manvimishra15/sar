from copy import deepcopy
from datetime import datetime
import random
from typing import Any, Dict
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from auth import router as auth_router
from engine.model_service import get_alerts, get_cases, predict_transaction

app = FastAPI(title="SentinelAI AML API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["Auth"])

SAR_DATABASE = []

KYC_DATABASE = {
    "KYC1001": {"name": "Rahul Sharma", "account": "ACC1001", "risk_profile": "HIGH", "segment": "Cross-Border Trader"},
    "KYC1002": {"name": "Ananya Verma", "account": "ACC1002", "risk_profile": "LOW", "segment": "Salaried Retail"},
    "KYC1003": {"name": "Mohit Jain", "account": "ACC1003", "risk_profile": "MEDIUM", "segment": "Importer"},
    "KYC1004": {"name": "Priya Nair", "account": "ACC1004", "risk_profile": "LOW", "segment": "Healthcare Professional"},
    "KYC1005": {"name": "Arjun Mehta", "account": "ACC1005", "risk_profile": "HIGH", "segment": "Cash-Intensive Business"},
    "KYC1006": {"name": "Neha Kulkarni", "account": "ACC1006", "risk_profile": "MEDIUM", "segment": "Fintech Consultant"},
    "KYC1007": {"name": "Crypto Trader X", "account": "ACC1007", "risk_profile": "HIGH", "segment": "Digital Asset Trader"},
    "KYC1008": {"name": "Sanjay Batra", "account": "ACC1008", "risk_profile": "MEDIUM", "segment": "Wholesale Merchant"},
    "KYC1009": {"name": "Meera Kapoor", "account": "ACC1009", "risk_profile": "LOW", "segment": "Teacher"},
    "KYC1010": {"name": "Ishaan Malhotra", "account": "ACC1010", "risk_profile": "HIGH", "segment": "Offshore Remitter"},
    "KYC1011": {"name": "Aditi Rao", "account": "ACC1011", "risk_profile": "MEDIUM", "segment": "Startup Founder"},
    "KYC1012": {"name": "Vikram Sethi", "account": "ACC1012", "risk_profile": "HIGH", "segment": "Luxury Goods Dealer"},
    "KYC1013": {"name": "Karan Oberoi", "account": "ACC1013", "risk_profile": "MEDIUM", "segment": "Export Agent"},
    "KYC1014": {"name": "Nisha Patel", "account": "ACC1014", "risk_profile": "LOW", "segment": "SME Accountant"},
    "KYC1015": {"name": "Farhan Ali", "account": "ACC1015", "risk_profile": "HIGH", "segment": "Crypto Arbitrage Desk"},
    "KYC1016": {"name": "Simran Gill", "account": "ACC1016", "risk_profile": "LOW", "segment": "Retail Banking"},
    "KYC1017": {"name": "Rohit Desai", "account": "ACC1017", "risk_profile": "MEDIUM", "segment": "Travel Operator"},
    "KYC1018": {"name": "Pooja Saxena", "account": "ACC1018", "risk_profile": "LOW", "segment": "Payroll Account"},
    "KYC1019": {"name": "Dev Khanna", "account": "ACC1019", "risk_profile": "HIGH", "segment": "High-Velocity Payments"},
    "KYC1020": {"name": "Riya Sen", "account": "ACC1020", "risk_profile": "MEDIUM", "segment": "Digital Marketplace Seller"},
}

CRYPTO_ANALYSIS_TEXT = (
    "CRYPTOCURRENCY ANALYSIS:\n"
    "The account shows interaction with digital assets.\n"
    "Patterns indicate possible wallet transfers, layering via crypto exchanges,\n"
    "and potential use of anonymization services."
)

def _generate_case_id() -> str:
    return f"SAR-{uuid4().hex[:8].upper()}"


def generate_features(user: Dict[str, Any]) -> Dict[str, Any]:
    risk_profile = str(user.get("risk_profile", "LOW")).upper()

    if risk_profile == "HIGH":
        features = {
            "amount_ngn": random.randint(500000, 2000000),
            "velocity_score": random.randint(70, 100),
            "geo_anomaly_score": random.randint(60, 100),
            "spending_deviation_score": random.uniform(2.0, 5.0),
            "txn_count_last_1h": random.randint(10, 50),
            "txn_count_last_24h": random.randint(50, 200),
            "merchant_fraud_rate": random.uniform(0.4, 0.9),
            "channel_risk_score": random.randint(60, 100),
            "location_fraud_risk": random.randint(60, 100),
            "persona_fraud_risk": random.randint(60, 100),
            "is_device_shared": random.choice([0, 1]),
            "is_ip_shared": random.choice([0, 1]),
            "is_night_txn": random.choice([0, 1]),
            "is_weekend": random.choice([0, 1]),
        }
    elif risk_profile == "MEDIUM":
        features = {
            "amount_ngn": random.randint(100000, 500000),
            "velocity_score": random.randint(40, 70),
            "geo_anomaly_score": random.randint(30, 60),
            "spending_deviation_score": random.uniform(1.0, 2.5),
            "txn_count_last_1h": random.randint(5, 15),
            "txn_count_last_24h": random.randint(20, 60),
            "merchant_fraud_rate": random.uniform(0.2, 0.5),
            "channel_risk_score": random.randint(30, 60),
            "location_fraud_risk": random.randint(30, 60),
            "persona_fraud_risk": random.randint(30, 60),
            "is_device_shared": random.choice([0, 1]),
            "is_ip_shared": random.choice([0, 1]),
            "is_night_txn": random.choice([0, 1]),
            "is_weekend": random.choice([0, 1]),
        }
    else:
        features = {
            "amount_ngn": random.randint(1000, 50000),
            "velocity_score": random.randint(5, 30),
            "geo_anomaly_score": random.randint(0, 20),
            "spending_deviation_score": random.uniform(0.1, 1.0),
            "txn_count_last_1h": random.randint(0, 5),
            "txn_count_last_24h": random.randint(1, 10),
            "merchant_fraud_rate": random.uniform(0.0, 0.2),
            "channel_risk_score": random.randint(0, 30),
            "location_fraud_risk": random.randint(0, 30),
            "persona_fraud_risk": random.randint(0, 30),
            "is_device_shared": 0,
            "is_ip_shared": 0,
            "is_night_txn": random.choice([0, 1]),
            "is_weekend": random.choice([0, 1]),
        }

    features["is_crypto_related"] = random.choice([0, 1])
    features["amount"] = float(features["amount_ngn"])
    features["behavior_deviation"] = float(features["spending_deviation_score"])
    features["crypto_flag"] = int(features["is_crypto_related"])
    features["foreign_txn"] = random.randint(12, 25) if risk_profile == "HIGH" else random.randint(3, 10) if risk_profile == "MEDIUM" else random.randint(0, 2)
    features["layering_score"] = round(random.uniform(0.65, 0.95), 2) if risk_profile == "HIGH" else round(random.uniform(0.25, 0.6), 2) if risk_profile == "MEDIUM" else round(random.uniform(0.0, 0.2), 2)
    features["smurfing_score"] = round(random.uniform(0.55, 0.9), 2) if risk_profile == "HIGH" else round(random.uniform(0.15, 0.45), 2) if risk_profile == "MEDIUM" else round(random.uniform(0.0, 0.15), 2)
    features["offshore_score"] = round(random.uniform(0.5, 0.9), 2) if risk_profile == "HIGH" else round(random.uniform(0.15, 0.4), 2) if risk_profile == "MEDIUM" else round(random.uniform(0.0, 0.1), 2)
    features["burst_score"] = round(random.uniform(0.6, 0.95), 2) if risk_profile == "HIGH" else round(random.uniform(0.25, 0.55), 2) if risk_profile == "MEDIUM" else round(random.uniform(0.0, 0.2), 2)
    features["salary"] = random.randint(120000, 250000)
    features["salary_vs_amount"] = round(features["amount_ngn"] / max(features["salary"], 1), 2)
    features["channel_Crypto"] = int(features["is_crypto_related"])
    features["channel_Wire"] = int(risk_profile in {"HIGH", "MEDIUM"} and not features["is_crypto_related"])
    features["channel_UPI"] = int(risk_profile == "LOW" and not features["is_crypto_related"])
    features["country_UAE"] = int(risk_profile == "HIGH")
    features["country_Singapore"] = int(risk_profile == "MEDIUM")
    features["country_India"] = int(risk_profile == "LOW")
    features["counterparty_Unknown"] = int(risk_profile == "HIGH")
    features["counterparty_Merchant"] = int(risk_profile == "MEDIUM")
    features["counterparty_Family"] = int(risk_profile == "LOW")
    return features


def _build_predict_payload(txn: Dict[str, Any]) -> Dict[str, Any]:
    payload = deepcopy(txn)
    kyc_id = str(payload.get("kyc_id", "") or "")
    kyc_record = KYC_DATABASE.get(kyc_id)

    if not kyc_record:
        payload.setdefault("case_id", _generate_case_id())
        return payload

    generated = generate_features(kyc_record)
    generated["kyc_id"] = kyc_id
    generated["customer_name"] = kyc_record.get("name")
    generated["account_number"] = kyc_record.get("account")
    generated["risk_profile"] = str(kyc_record.get("risk_profile", "LOW")).upper()
    generated["segment"] = kyc_record.get("segment")
    generated.setdefault("customer_id", kyc_id)
    generated.setdefault("case_id", _generate_case_id())
    print("FEATURES USED:", generated)
    return generated


def _resolve_report_status(risk_score: float, decision: str) -> str:
    if decision == "AUTO_SAR":
        return "HIGH"
    if decision == "HUMAN_REVIEW":
        return "MEDIUM"
    if risk_score >= 70:
        return "HIGH"
    if risk_score >= 40:
        return "MEDIUM"
    return "LOW"


def _find_report(report_id: str):
    return next((item for item in SAR_DATABASE if item.get("id") == report_id), None)


@app.get("/")
def home():
    return {"message": "AML API running"}


@app.post("/predict")
def predict(txn: Dict[str, Any]):
    payload = _build_predict_payload(txn)
    result = predict_transaction(payload)

    risk_score = float(result.get("risk_score", 0) or 0)
    normalized_risk = risk_score / 100 if risk_score > 1 else risk_score
    if normalized_risk > 0.75:
        decision = "AUTO_SAR"
    elif normalized_risk > 0.4:
        decision = "HUMAN_REVIEW"
    else:
        decision = "NO_ACTION"

    result["decision"] = decision
    sar_text = str(result.get("sar_text", "") or "")
    risk_lines = []
    if normalized_risk > 0.75:
        risk_lines = [
            "High velocity transactions detected",
            "Unusual geographic behavior",
            "Rapid fund movement",
        ]
    elif normalized_risk <= 0.4:
        risk_lines = ["No significant anomalies"]

    if risk_lines:
        sar_text = f"{sar_text}\n\n" + "\n".join(risk_lines)

    if int(payload.get("is_crypto_related", 0)) == 1:
        sar_text = (
            f"{sar_text}\n\n"
            "CRYPTO ANALYSIS:\n"
            "The account is linked with cryptocurrency activity.\n"
            "Indicators include rapid wallet transfers, exchange interactions,\n"
            "and potential anonymization patterns."
        )

    if CRYPTO_ANALYSIS_TEXT not in sar_text:
        sar_text = f"{sar_text}\n\n{CRYPTO_ANALYSIS_TEXT}".strip()
        result["sar_text"] = sar_text

    result["sar_text"] = sar_text
    timestamp = datetime.now().isoformat()
    case_id = str(result.get("case_id") or payload.get("case_id") or _generate_case_id())
    customer_name = str(payload.get("customer_name") or txn.get("name") or txn.get("customer_id") or "Unknown Customer")
    account_number = str(payload.get("account_number") or txn.get("account") or "N/A")

    sar_entry = {
        "id": case_id,
        "kyc": payload.get("kyc_id"),
        "name": customer_name,
        "account": account_number,
        "risk_score": risk_score,
        "status": _resolve_report_status(risk_score, decision),
        "decision": decision,
        "timestamp": timestamp,
        "sar_text": sar_text,
    }

    existing_index = next((index for index, item in enumerate(SAR_DATABASE) if item.get("id") == case_id), None)
    if existing_index is None:
        SAR_DATABASE.insert(0, sar_entry)
    else:
        SAR_DATABASE[existing_index] = sar_entry

    result["report_id"] = case_id
    result["name"] = customer_name
    result["account"] = account_number
    result["kyc_id"] = payload.get("kyc_id")
    result["risk_profile"] = payload.get("risk_profile")
    result["timestamp"] = timestamp
    return result


@app.get("/cases")
def list_cases():
    return get_cases()


@app.get("/alerts")
def list_alerts():
    return get_alerts()


@app.get("/reports")
def list_reports():
    return list(SAR_DATABASE)


@app.get("/reports/{report_id}")
def get_report(report_id: str):
    report = _find_report(report_id)
    if not report:
        return {"error": "Report not found"}
    return report


@app.get("/reports/{report_id}/download")
def download_report(report_id: str):
    report = _find_report(report_id)
    if not report:
        return PlainTextResponse("Report not found", status_code=404)

    return PlainTextResponse(
        report["sar_text"],
        headers={"Content-Disposition": f'attachment; filename="{report_id}.txt"'},
    )
