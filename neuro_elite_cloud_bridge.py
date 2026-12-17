import json
import os
from flask import Flask, jsonify, request

app = Flask(__name__)
DATA_FILE = os.environ.get("NEURO_ELITE_DATA_FILE", "neuro_elite_state.json")


def load_state():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(payload):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "neuro-elite-cloud-bridge"}), 200


@app.route("/state", methods=["GET", "POST", "PUT", "OPTIONS"])
def sync_state():
    if request.method == "OPTIONS":
        return ("", 204)
    if request.method == "GET":
        return jsonify(load_state()), 200

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON payload"}), 400
    save_state(data)
    return jsonify({"status": "saved"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
