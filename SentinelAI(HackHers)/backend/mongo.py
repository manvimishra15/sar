import requests

url = "http://localhost:5000/view-report"

data = {
    "customer_id": "C101",
    "amount": 75000,
    "risk": "HIGH"
}

response = requests.post(url, json=data)

print("Status:", response.status_code)
print("Response:", response.json())