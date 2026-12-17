import json
import os
from datetime import datetime
from flask import Flask, jsonify, request

app = Flask(__name__)

DATA_FILE = "academic_cloud_data.json"

DEFAULT_COURSES = [
    {"name": "التشريح 3", "code": "MEAN-3-03", "credits": 4, "grade": None},
    {"name": "الفيزيولوجيا 2", "code": "MEPH-2-02", "credits": 5, "grade": None},
    {"name": "علم الأنسجة 2", "code": "MEPA-3-02", "credits": 4, "grade": None},
    {"name": "علم المناعة", "code": "MEBI-3-04", "credits": 2, "grade": None},
    {"name": "علم البيئة", "code": "UR-2-09", "credits": 2, "grade": None},
]

DEFAULT_PREVIOUS_SEMESTERS = [
    {"id": "sem_prev_1", "title": "فصل سابق 1", "gpa": "81.2%", "courses": []},
    {"id": "sem_prev_2", "title": "فصل سابق 2 (تراكمي)", "gpa": "88%", "courses": []},
]


def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "institution": "Syrian Private University (SPU)",
        "portal": "Learnata",
        "semester": "الفصل الأول 2026/2027",
        "courses": DEFAULT_COURSES,
        "previousSemesters": DEFAULT_PREVIOUS_SEMESTERS,
        "updatedAt": datetime.utcnow().isoformat() + "Z",
    }


def save_data(payload):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Accept"
    return response


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "service": "Neuro Elite Cloud Bridge",
        "syncEndpoint": "/api/v1/academic/sync",
    })


@app.route("/api/v1/academic/sync", methods=["GET", "POST", "OPTIONS"])
def academic_sync():
    if request.method == "OPTIONS":
        return ("", 204)

    current = load_data()

    if request.method == "POST":
        body = request.get_json(silent=True) or {}
        if "courses" in body and isinstance(body["courses"], list):
            current["courses"] = body["courses"]
        if "previousSemesters" in body and isinstance(body["previousSemesters"], list):
            current["previousSemesters"] = body["previousSemesters"]
        if "semester" in body:
            current["semester"] = body["semester"]
        current["updatedAt"] = datetime.utcnow().isoformat() + "Z"
        save_data(current)

    return jsonify(current), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
