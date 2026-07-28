import os
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
from app.main import app, initialize_database

def setup_module(): initialize_database()

def test_dashboard():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert b"Engineering Team Dashboard" in response.data

def test_health():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"

def test_metrics():
    response = app.test_client().get("/metrics")
    assert response.status_code == 200
    assert b"employee_portal_requests_total" in response.data

def test_add_employee():
    response = app.test_client().post("/employees", json={"name":"Jordan Lee","role":"Platform Engineer","department":"Platform","location":"Remote"})
    assert response.status_code == 201
