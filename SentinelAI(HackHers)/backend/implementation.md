# AML Fraud Detection System — Implementation Guide

## Overview

An end-to-end **Anti-Money Laundering (AML) and Fraud Detection System** for financial institutions. The system ingests transaction data, scores it with an XGBoost ML model enriched by a context-aware rule layer, auto-generates Suspicious Activity Reports (SARs), persists results to MongoDB and CSV, and surfaces everything in interactive dashboards.

---

## Architecture

```
Raw Data (CSV)
     │
     ▼
prepare_data.py          ← Data cleaning & feature engineering
     │
     ▼
modeltrain/train.py      ← XGBoost training → fraud_model.pkl + scaler.pkl
     │
     ├─► engine/model_service.py    ← Real-time inference (FastAPI)
     │         │
     │         ▼
     │   engine/care_model.py       ← Context-aware multi-signal layer
     │         │
     │         ├─► utils/report_generator.py  ← SAR narrative generation
     │         ├─► utils/llm_engine.py         ← HuggingFace LLM narrative
     │         ├─► utils/storage_handler.py    ← CSV + MongoDB persistence
     │         └─► audit/audit_log.py          ← Audit trail (JSON)
     │
     ├─► main.py       (FastAPI REST API — port 8000)
     ├─► mongo1.py     (Flask REST API  — port 5000)
     └─► app.py        (Streamlit dashboard)
```

---

## Directory Structure

```
aml-fraud-system/
├── app.py                   # Streamlit compliance dashboard
├── main.py                  # FastAPI microservice (predict / cases / alerts)
├── models.py                # Pydantic request models
├── mongo.py                 # Quick HTTP test against Flask endpoint
├── mongo1.py                # Flask + PyMongo view-report service
├── ppt_demo.py              # PDF SAR reader (regex extraction demo)
├── prepare_data.py          # Data cleaning & feature engineering pipeline
├── run_analyst.py           # MongoDB natural-language query runner
│
├── audit/
│   ├── audit_log.py         # Appends decisions to audit_logs.json
│   └── __init__.py
│
├── engine/
│   ├── model_service.py     # Loads pkl files, runs predictions
│   ├── care_model.py        # Context + counterparty + network risk layer
│   └── __init__.py
│
├── modeltrain/
│   ├── train.py             # Full training pipeline
│   ├── fraud_model.pkl      # Pre-trained XGBoost model (2.6 MB)
│   ├── scaler.pkl           # Fitted StandardScaler
│   └── __init__.py
│
├── utils/
│   ├── query_engine.py      # NL → MongoDB query builder
│   ├── analyst_engine.py    # (duplicate of query_engine.py)
│   ├── llm_engine.py        # HuggingFace distilgpt2 narrative generator
│   ├── report_generator.py  # Rule-based SAR report generator
│   ├── storage_handler.py   # CSV export + MongoDB Atlas uploader
│   └── __init__.py
│
├── uploads/                 # Sample PDF / image assets
├── audit_logs.json          # Append-only audit trail
├── requirements.txt
└── .gitignore
```

---

## Module Details

### 1. Data Preparation — `prepare_data.py`

**Purpose:** Cleans raw CSV files and engineers features for model training.

**Input files expected:**
- `data/customers_kyc.csv`
- `data/sar_big.csv`

**Steps:**
1. Load and deduplicate both CSVs.
2. Fill nulls: numeric columns → median; categorical → `"Unknown"`.
3. Engineer features:
   - `age_group` — binned customer age
   - `kyc_risk` — derived from KYC verification status
   - `high_amount_flag` — 1 if transaction amount above threshold
   - `velocity_score` — transaction count in rolling window
   - `geo_crypto_risk` — combined geography and crypto exposure score
4. Merge KYC + SAR on customer ID.
5. Output → `data/aml_master_clean.csv`

---

### 2. Model Training — `modeltrain/train.py`

**Purpose:** Trains the XGBoost fraud classifier.

**Input:** `data/real_aml.csv`

**14 Features:**
| Feature | Description |
|---|---|
| `amount_ngn` | Transaction amount (NGN) |
| `velocity_score` | Short-window transaction frequency |
| `geo_anomaly_score` | Geographic deviation score |
| `spending_deviation_score` | Deviation from historical spend |
| `txn_count_last_1h` | Transactions in last hour |
| `txn_count_last_24h` | Transactions in last 24 h |
| `merchant_fraud_rate` | Fraud rate for merchant category |
| `channel_risk_score` | Risk score of payment channel |
| `location_fraud_risk` | Location-level fraud risk |
| `persona_fraud_risk` | Customer persona risk tier |
| `is_device_shared` | Device shared across accounts (0/1) |
| `is_ip_shared` | IP shared across accounts (0/1) |
| `is_night_txn` | Nighttime transaction flag (0/1) |
| `is_weekend` | Weekend transaction flag (0/1) |

**XGBoost hyperparameters:**
```
n_estimators   = 600
max_depth      = 5
learning_rate  = 0.03
gamma          = 1
reg_alpha      = 2
reg_lambda     = 2
scale_pos_weight = <class imbalance ratio>
```

**Outputs:**
- `saved_model/fraud_model.pkl`
- `saved_model/scaler.pkl`
- Classification report at 30% probability threshold

---

### 3. Inference Engine — `engine/model_service.py`

**Purpose:** Loads saved model artefacts and scores individual transactions.

**Decision thresholds:**
| Probability | Decision |
|---|---|
| ≥ 0.85 | `AUTO_SAR` |
| 0.60 – 0.84 | `HUMAN_REVIEW` |
| < 0.60 | `SAFE` |

**Key functions:**
- `predict_transaction(data: dict) → dict` — returns `risk_score` and `decision`
- `classify_case(prob, data) → str` — pure threshold logic

---

### 4. Context-Aware Risk Engine — `engine/care_model.py`

**Purpose:** Adds a second layer of interpretable signals on top of the ML probability.

**Counterparty risk map (0–70):**
Hospital → 0, Pharmacy → 5, … Unknown → 70

**Signals scored in `analyze_context(row)`:**
- `salary_vs_amount` — amount >> known salary
- `behavior_deviation` — spending deviation threshold
- `emergency_pattern` — hospital/pharmacy counterparty + night flag
- `repeat_spike_pattern` — high velocity + high amount
- `counterparty_risk` — from lookup table
- `network_risk` — shared device or IP

**Multi-signal decision (`multi_signal_decision`):**
| Signals triggered | Decision |
|---|---|
| 3 or more | `AUTO_SAR` |
| 2 | `HUMAN_REVIEW` |
| 0–1 | `NO_ACTION` |

**Intent classification (`infer_intent`):**
- Primary Orchestrator, Money Mule, Active Fraudster, Victim, Negligent

**Typology classification (`classify_typology`):**
- Money Laundering, Crypto Fraud, Structuring, Cross-Border Laundering, General Fraud

---

### 5. Report Generation — `utils/report_generator.py`

**Purpose:** Generates formatted SAR narratives without requiring the LLM.

**Functions:**
- `generate_dynamic_reasons(row, prob)` — lists triggered risk flags
- `generate_recommendation()` — samples 2 regulatory recommendations
- `generate_sar_report(row, prob)` — full multi-section SAR document (tabular)
- `generate_summary_report(row, prob)` — short dict for MongoDB storage

---

### 6. LLM Narrative Engine — `utils/llm_engine.py`

**Purpose:** Optional HuggingFace LLM for free-text SAR narrative generation.

**Model:** `distilgpt2` (loaded via `transformers.pipeline`)

**Config:**
```
max_new_tokens = 120
temperature    = 0.9
top_p          = 0.95
```

> **Note:** `distilgpt2` is a lightweight demo model. For production, replace with a fine-tuned financial LLM or a Claude API call.

---

### 7. Storage Handler — `utils/storage_handler.py`

**Purpose:** Persists case results to CSV and MongoDB Atlas.

**CSV outputs:**
- `data/sar_cases.csv`
- `data/human_cases.csv`

**MongoDB Atlas:**
- Connection: `mongodb+srv://...@cluster0.scgtkxp.mongodb.net/`
- Database: `aml_bank`
- Collections: `sar_cases`, `human_cases`

> **Security warning:** Credentials are hardcoded. Move to environment variables before deploying. Use a `.env` file with `python-dotenv`.

---

### 8. Query Engine — `utils/query_engine.py`

**Purpose:** Converts natural-language analyst prompts to MongoDB filter queries.

**Supported keywords → filters:**
| Prompt keyword | MongoDB filter |
|---|---|
| `high risk` | `risk_score: {$gt: 0.85}` |
| `medium risk` | `risk_score: {$gt: 0.60, $lte: 0.85}` |
| `geo anomaly` | `geo_anomaly_score: {$gt: 50}` |
| `high amount` | `amount_ngn: {$gt: 500000}` |

---

### 9. Audit Trail — `audit/audit_log.py`

**Purpose:** Appends a JSON record for every model decision.

**Logged fields:**
```json
{
  "timestamp": "ISO-8601",
  "customer_id": "...",
  "model_version": "1.0",
  "fraud_probability": 0.92,
  "decision": "AUTO_SAR",
  "signals_triggered": ["velocity", "geo_anomaly"],
  "reasons": ["..."]
}
```

**Storage:** `audit_logs.json` (append mode, newline-delimited JSON)

---

### 10. FastAPI Service — `main.py`

**Endpoints:**
| Method | Path | Description |
|---|---|---|
| `POST` | `/predict` | Score a transaction, returns risk_score + decision |
| `GET` | `/cases` | Returns stub case list |
| `GET` | `/alerts` | Returns stub alerts list |

**Run:**
```bash
uvicorn main:app --reload --port 8000
```

---

### 11. Flask Service — `mongo1.py`

**Endpoints:**
| Method | Path | Description |
|---|---|---|
| `POST` | `/view-report` | Insert a report into MongoDB |
| `GET` | `/view-report` | Fetch all reports from MongoDB |

**Run:**
```bash
python mongo1.py   # starts on port 5000
```

---

### 12. Streamlit Dashboard — `app.py`

**Features:**
- Transaction risk scoring with model + context layer
- Case management (SAR queue, human review queue)
- Audit trail viewer
- Plotly charts (risk distribution, trend lines)

**Run:**
```bash
streamlit run app.py
```

---

## Setup & Installation

### Prerequisites
- Python 3.10+
- MongoDB Atlas account (or local MongoDB 6+)
- 4 GB RAM minimum (8 GB recommended for LLM)

### Steps

```bash
# 1. Clone repository
git clone <repo-url>
cd aml-fraud-system

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables (create .env file)
MONGO_URI=mongodb+srv://<user>:<pass>@cluster0.scgtkxp.mongodb.net/
MONGO_LOCAL=mongodb://localhost:27017/

# 5. Prepare data (if starting from raw CSVs)
python prepare_data.py

# 6. Train model (optional – pre-trained pkl files included)
python modeltrain/train.py

# 7. Start services
uvicorn main:app --reload --port 8000   # FastAPI
python mongo1.py                         # Flask (separate terminal)
streamlit run app.py                     # Dashboard (separate terminal)
```

---

## Data Flow

```
Transaction Input
       │
       ▼
StandardScaler.transform()          ← scaler.pkl
       │
       ▼
XGBClassifier.predict_proba()       ← fraud_model.pkl
       │
       ▼
model_service.classify_case()       ← threshold logic
       │
       ├─► care_model.analyze_context()    ← add context signals
       │         └─► multi_signal_decision()
       │
       ├─► report_generator.generate_sar_report()
       ├─► audit_log.log_decision()
       └─► storage_handler.save_reports()
                 ├─► CSV (data/)
                 └─► MongoDB Atlas (aml_bank)
```

---

## Known Issues & Improvement Areas

| Area | Issue | Recommendation |
|---|---|---|
| Security | MongoDB credentials hardcoded in `storage_handler.py` | Use `python-dotenv` + `.env` file |
| LLM Quality | `distilgpt2` produces low-quality financial text | Replace with Claude API or fine-tuned model |
| Duplicate Code | `analyst_engine.py` == `query_engine.py` | Delete one, import from the other |
| SAR Data | Names, IPs, account numbers are randomly generated | Wire to real customer master data |
| API Design | FastAPI and Flask running as separate services | Consolidate into single FastAPI app |
| Model Path | `app.py` loads from `saved_model/`; `train.py` saves to `saved_model/` | Confirm path consistency |
| Testing | No test suite present | Add `pytest` unit tests for engine and utils |
| Environment | No `.env.example` file | Add template for required env vars |
