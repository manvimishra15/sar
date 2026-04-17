import json
import os
from datetime import datetime

AUDIT_FILE = os.path.join(os.path.dirname(__file__), "..", "audit_logs.json")


def _load():
    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save(logs):
    with open(AUDIT_FILE, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2, ensure_ascii=False)


def log_decision(customer_id, prob, decision, signals, reasons,
                 analyst=None, top_features=None, txn_snapshot=None):
    """
    Persists a full decision record.

    Parameters
    ----------
    customer_id   : str   – case / transaction identifier
    prob          : float – raw fraud probability (0-1)
    decision      : str   – AUTO_SAR | HUMAN_REVIEW | NO_ACTION
    signals       : list  – list of {signal, value, threshold, detail} dicts
    reasons       : list  – human-readable reason strings
    analyst       : str   – name of logged-in analyst (optional)
    top_features  : list  – [{feature, importance, value}, …] top-10 (optional)
    txn_snapshot  : dict  – key transaction fields for reproducibility (optional)
    """
    entry = {
        "event":             "DECISION",
        "time":              str(datetime.now()),
        "customer_id":       customer_id,
        "model_version":     "v1.0",
        "fraud_probability": round(float(prob), 4),
        "risk_score_pct":    round(float(prob) * 100, 2),
        "decision":          decision,
        "signals_triggered": signals,           # now a named list
        "signal_count":      len(signals),
        "reasons":           reasons,
        "analyst":           analyst or "system",
        "top_features":      top_features or [],
        "txn_snapshot":      txn_snapshot or {},
    }
    logs = _load()
    logs.append(entry)
    _save(logs)


def log_human_edit(customer_id, section, original_text, edited_text, analyst):
    """Records every analyst edit with a before/after diff."""
    entry = {
        "event":        "HUMAN_EDIT",
        "time":         str(datetime.now()),
        "customer_id":  customer_id,
        "analyst":      analyst,
        "section":      section,
        "original":     original_text,
        "edited":       edited_text,
        "char_delta":   len(edited_text) - len(original_text),
    }
    logs = _load()
    logs.append(entry)
    _save(logs)


def log_approval(customer_id, analyst, decision, narrative_snapshot):
    """Records the final approval event with the submitted narrative."""
    entry = {
        "event":             "APPROVAL",
        "time":              str(datetime.now()),
        "customer_id":       customer_id,
        "analyst":           analyst,
        "decision":          decision,
        "narrative_snapshot": narrative_snapshot,
    }
    logs = _load()
    logs.append(entry)
    _save(logs)


def get_case_trail(customer_id):
    """Returns all audit entries for a given customer/case ID."""
    return [e for e in _load() if e.get("customer_id") == customer_id]
