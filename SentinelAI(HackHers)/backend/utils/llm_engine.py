from transformers import pipeline

llm = pipeline(
    "text-generation",
    model="distilgpt2",
    pad_token_id=50256
)

def generate_llm_report(prompt):

    result = llm(
        prompt,
        max_new_tokens=120,
        do_sample=True,
        temperature=0.9,
        top_p=0.95
    )

    return result[0]["generated_text"]

def build_prompt(row, prob):

    return f"""
You are a professional AML analyst.

Transaction:
Amount: {row['amount_ngn']}
Velocity: {row['velocity_score']}
Geo Risk: {row['geo_anomaly_score']}
Fraud Probability: {round(prob,3)}

Explain why suspicious and what action to take.
"""