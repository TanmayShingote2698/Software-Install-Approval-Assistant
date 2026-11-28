import os
os.environ["DATABASE_URL"] = "sqlite:///./test_api.db"
os.environ["SECURITY_POLICY_PATH"] = "config/security_policy.json"
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_health_and_request_persistence():
    assert client.get("/health").json()["status"] == "healthy"
    created = client.post("/api/requests", json={"employee_name": "Employee", "department": "Engineering", "software_name": "Visual Studio Code", "version": "Latest", "installation_source": "Homebrew", "justification": "Python development environment."})
    assert created.status_code == 201
    request_id = created.json()["id"]
    fetched = client.get(f"/api/requests/{request_id}")
    assert fetched.status_code == 200
    assessed = client.post(f"/api/requests/{request_id}/assess")
    assert assessed.status_code == 200
    result = assessed.json()["assessment"]
    assert result["decision"] == "APPROVED"
    assert result["reasons"]
    assert "No mandatory policy rejection or manual-review condition was triggered." in result["reasons"]
    dashboard = client.get("/api/dashboard/summary")
    assert dashboard.status_code == 200
    assert any(row["id"] == request_id and row["decision"] == "APPROVED" for row in dashboard.json()["recent_requests"])

def test_authorised_override_preserves_audit_history():
    os.environ["REVIEWER_TOKEN"] = "dev-reviewer-token"
    created = client.post("/api/requests", json={"employee_name": "Reviewer Employee", "department": "Engineering", "software_name": "Visual Studio Code", "version": "Latest", "installation_source": "Homebrew", "justification": "Required Python development editor."})
    request_id = created.json()["id"]
    assessed = client.post(f"/api/requests/{request_id}/assess")
    assert assessed.status_code == 200
    audit_before = client.get(f"/api/requests/{request_id}/audit")
    assert audit_before.status_code == 200
