from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient

app = Flask(__name__)
CORS(app)

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["aml_db"]
collection = db["reports"]


# Route: GET + POST dono allow
@app.route('/view-report', methods=['GET', 'POST'])
def view_report():
    # 👉 POST: data insert karega
    if request.method == 'POST':
        data = request.json

        if not data:
            return jsonify({"error": "No data received"}), 400

        collection.insert_one(data)
        return jsonify({
            "message": "✅ Report saved to MongoDB",
            "data": data
        })

    # 👉 GET: data fetch karega
    reports = list(collection.find({}, {"_id": 0}))
    return jsonify({
        "message": "📊 Reports fetched",
        "data": reports
    })


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)