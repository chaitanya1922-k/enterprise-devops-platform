import os
import time
from flask import Flask, jsonify, render_template, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///employees.db")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

REQUESTS = Counter("employee_portal_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("employee_portal_request_latency_seconds", "Request latency", ["endpoint"])

SAMPLE_EMPLOYEES = [
    ("Chaitanya Reddy", "DevOps Engineer", "Platform Engineering", "Dallas, TX"),
    ("Alex Morgan", "Cloud Engineer", "Cloud Infrastructure", "Austin, TX"),
    ("Priya Sharma", "Site Reliability Engineer", "Reliability", "Chicago, IL"),
    ("Daniel Kim", "Backend Developer", "Application Engineering", "Seattle, WA"),
    ("Sophia Martinez", "QA Automation Engineer", "Quality Engineering", "Phoenix, AZ"),
    ("Ethan Williams", "Security Engineer", "Cybersecurity", "New York, NY"),
]


def initialize_database() -> None:
    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                role VARCHAR(100) NOT NULL,
                department VARCHAR(100) NOT NULL,
                location VARCHAR(100) NOT NULL
            )
        """))
        if connection.execute(text("SELECT COUNT(*) FROM employees")).scalar_one() == 0:
            for name, role, department, location in SAMPLE_EMPLOYEES:
                connection.execute(
                    text("INSERT INTO employees (name, role, department, location) VALUES (:name,:role,:department,:location)"),
                    {"name": name, "role": role, "department": department, "location": location},
                )


@app.before_request
def start_timer():
    request._start_time = time.perf_counter()


@app.after_request
def record_metrics(response):
    endpoint = request.endpoint or "unknown"
    REQUESTS.labels(request.method, endpoint, response.status_code).inc()
    LATENCY.labels(endpoint).observe(time.perf_counter() - getattr(request, "_start_time", time.perf_counter()))
    response.headers["X-App-Version"] = os.getenv("APP_VERSION", "local")
    return response


@app.get("/")
def dashboard():
    return render_template("index.html", version=os.getenv("APP_VERSION", "local"))


@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return jsonify(status="healthy", version=os.getenv("APP_VERSION", "local")), 200
    except SQLAlchemyError:
        return jsonify(status="unhealthy"), 503


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.get("/employees")
def list_employees():
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT id,name,role,department,location FROM employees ORDER BY id")).mappings().all()
    return jsonify([dict(row) for row in rows])


@app.post("/employees")
def add_employee():
    data = request.get_json(silent=True) or {}
    fields = ["name", "role", "department", "location"]
    if any(not str(data.get(field, "")).strip() for field in fields):
        return jsonify(error="All fields are required"), 400
    clean = {field: str(data[field]).strip() for field in fields}
    with engine.begin() as connection:
        result = connection.execute(
            text("INSERT INTO employees (name,role,department,location) VALUES (:name,:role,:department,:location)"), clean
        )
    return jsonify(id=result.lastrowid, **clean), 201


@app.delete("/employees/<int:employee_id>")
def delete_employee(employee_id: int):
    with engine.begin() as connection:
        result = connection.execute(text("DELETE FROM employees WHERE id=:id"), {"id": employee_id})
    if result.rowcount == 0:
        return jsonify(error="Employee not found"), 404
    return "", 204


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5001")))
