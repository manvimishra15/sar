import pandas as pd
import os
from pymongo import MongoClient
from datetime import datetime

client = MongoClient("mongodb+srv://kritika:Urvashi08@cluster0.scgtkxp.mongodb.net/?retryWrites=true&w=majority")

db = client["aml_bank"]

collection_sar = db["sar_cases"]
collection_human = db["human_cases"]

def save_reports(sar_data, human_data):

    os.makedirs("data", exist_ok=True)

    # ✅ CSV SAVE (FULL REPORT)
    pd.DataFrame(sar_data).to_csv("data/sar_cases.csv", index=False)
    pd.DataFrame(human_data).to_csv("data/human_cases.csv", index=False)

    print("✅ CSV saved")

    # ============================================
    # 🔥 MONGO SAVE (SUMMARY ONLY)
    # ============================================

    import numpy as np

    def convert_numpy(obj):

        if isinstance(obj, dict):
            return {k: convert_numpy(v) for k, v in obj.items()}

        elif isinstance(obj, list):
            return [convert_numpy(i) for i in obj]

        elif isinstance(obj, (np.float32, np.float64)):
            return float(obj)

        elif isinstance(obj, (np.int32, np.int64)):
            return int(obj)

        else:
            return obj

    clean_sar = [convert_numpy(doc) for doc in sar_data]
    clean_human = [convert_numpy(doc) for doc in human_data]

    # 🔥 SAR → SUMMARY VERSION
    mongo_sar = []

    for doc in clean_sar:

        mongo_doc = doc.copy()

        # 👇 YAHI MAGIC HAI
        if "summary" in doc:
            mongo_doc["report"] = doc["summary"]

        mongo_doc.pop("summary", None)

        mongo_doc["stored_at"] = datetime.utcnow()

        mongo_sar.append(mongo_doc)

    # 🔥 HUMAN → already short (optional same logic)
    mongo_human = []

    for doc in clean_human:

        doc["stored_at"] = datetime.utcnow()
        mongo_human.append(doc)

    # 🔥 INSERT
    if mongo_sar:
        collection_sar.insert_many(mongo_sar)
        print(f"🔥 {len(mongo_sar)} SAR saved to MongoDB (summary)")

    if mongo_human:
        collection_human.insert_many(mongo_human)
        print(f"🔥 {len(mongo_human)} HUMAN saved to MongoDB")