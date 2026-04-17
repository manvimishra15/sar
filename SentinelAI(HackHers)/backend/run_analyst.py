from pymongo import MongoClient
from utils.query_engine import build_query

client = MongoClient("mongodb+srv://kritika:Urvashi08@cluster0.scgtkxp.mongodb.net/?retryWrites=true&w=majority")
db = client["aml_bank"]

def fetch_cases(query):
    return list(db["sar_cases"].find(query).limit(5))


def generate_summary(cases):

    if not cases:
        return "No matching cases found."

    output = "🚨 Matching Suspicious Transactions:\n\n"

    for c in cases:
        output += f"""
Amount: ₹{c.get('amount')}
Risk: {round(c.get('fraud_probability', 0), 2)}
Summary: {c.get('report', {}).get('summary', '')}
-------------------------
"""

    return output


def run_analyst(prompt):

    query = build_query(prompt)
    cases = fetch_cases(query)
    report = generate_summary(cases)

    return report