# app.py
from flask import Flask, request, jsonify
from pymongo import MongoClient
from datetime import datetime
import os
import logging

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

# Build Mongo URI from env vars (Kubernetes will provide these)
MONGO_USER = os.environ.get("MONGO_USER")
MONGO_PASSWORD = os.environ.get("MONGO_PASSWORD")
MONGO_HOST = os.environ.get("MONGO_HOST", "mongo")   # default service name in k8s
MONGO_PORT = os.environ.get("MONGO_PORT", "27017")

if MONGO_USER and MONGO_PASSWORD:
    MONGO_URI = f"mongodb://{MONGO_USER}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}/?authSource=admin"
else:
    # fallback to MONGODB_URI if provided, else localhost (useful for local dev)
    MONGO_URI = os.environ.get("MONGODB_URI", f"mongodb://{MONGO_HOST}:{MONGO_PORT}/")

logging.info("Using Mongo URI host: %s", MONGO_HOST)

# Create client (lazy connection)
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client.flask_db
collection = db.data

@app.route('/')
def index():
    return f"Welcome to the Flask app! The current time is: {datetime.now()}"

@app.route('/data', methods=['GET','POST'])
def data():
    try:
        if request.method == 'POST':
            payload = request.get_json(silent=True)
            if payload is None:
                return jsonify({"error":"Invalid or missing JSON body"}), 400
            if not isinstance(payload, dict):
                return jsonify({"error":"JSON must be an object"}), 400

            # attempt insert (will raise if DB unreachable)
            collection.insert_one(payload)
            return jsonify({"status":"Data inserted"}), 201

        # GET
        docs = list(collection.find({}, {"_id": 0}))
        return jsonify(docs), 200

    except Exception as e:
        logging.exception("DB error on /data")
        return jsonify({"error": "Database unavailable", "details": str(e)}), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
