def build_query(prompt):

    query = {}

    prompt = prompt.lower()

    if "high risk" in prompt:
        query["fraud_probability"] = {"$gt": 0.7}

    if "medium risk" in prompt:
        query["fraud_probability"] = {"$gt": 0.45, "$lte": 0.7}

    if "geo anomaly" in prompt:
        query["geo_risk"] = {"$gt": 0.6}

    if "high amount" in prompt or "amount >" in prompt:
        query["amount"] = {"$gt": 500000}

    return query