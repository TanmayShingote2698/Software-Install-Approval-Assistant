import os
os.environ["DATABASE_URL"] = "sqlite:///./test_api.db"
os.environ["SECURITY_POLICY_PATH"] = "config/security_policy.json"
from fastapi.testclient import TestClient
from backend.main import app, assessment_service

client = TestClient(app)

def fake_intelligence(software_name, source, version):
    return {
        "status": "VERIFIED",
        "official_source": source == "Homebrew",
        "evidence": ["NVD mock returned no CVE candidates."],
        "vulnerability_status": "AVAILABLE",
        "vulnerabilities": [],
    }

def test_health_and_request_persistence(monkeypatch):
    monkeypatch.setattr(assessment_service.intelligence, "verify", fake_intelligence)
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

def test_authorised_override_preserves_audit_history(monkeypatch):
    monkeypatch.setattr(assessment_service.intelligence, "verify", fake_intelligence)
    os.environ["REVIEWER_TOKEN"] = "dev-reviewer-token"
    created = client.post("/api/requests", json={"employee_name": "Reviewer Employee", "department": "Sales", "software_name": "AnyDesk", "version": "Latest", "installation_source": "Homebrew", "justification": "Customer demo support requiring approved remote access."})
    request_id = created.json()["id"]
    assessed = client.post(f"/api/requests/{request_id}/assess")
    assert assessed.status_code == 200
    assert assessed.json()["assessment"]["decision"] == "MANUAL_REVIEW"
    review_payload = {
        "reviewer_id": "security-reviewer",
        "updated_decision": "APPROVED",
        "override_reason": "Remote access verified against approved customer demo ticket SEC-123.",
        "reviewer_token": "wrong-token",
    }
    unauthorized = client.post(f"/api/reviews/{request_id}/decision", json=review_payload)
    assert unauthorized.status_code == 403

    review_payload["reviewer_token"] = "dev-reviewer-token"
    overridden = client.post(f"/api/reviews/{request_id}/decision", json=review_payload)
    assert overridden.status_code == 200
    assert overridden.json()["original_decision"] == "MANUAL_REVIEW"
    assert overridden.json()["decision"] == "APPROVED"
    persisted = client.get(f"/api/requests/{request_id}")
    assert persisted.json()["assessment"]["decision"] == "APPROVED"
    audit_before = client.get(f"/api/requests/{request_id}/audit")
    assert audit_before.status_code == 200
    audit = audit_before.json()
    assert [entry["action"] for entry in audit] == ["ASSESSMENT_CREATED", "REVIEWER_OVERRIDE"]
    assert audit[1]["previous_decision"] == "MANUAL_REVIEW"
    assert audit[1]["new_decision"] == "APPROVED"
    assert audit[1]["actor"] == "security-reviewer"
    assert audit[1]["reason"] == review_payload["override_reason"]

def test_reassessment_records_decision_change(monkeypatch):
    monkeypatch.setattr(assessment_service.intelligence, "verify", fake_intelligence)
    created = client.post("/api/requests", json={
        "employee_name": "Recheck Employee",
        "department": "Engineering",
        "software_name": "Visual Studio Code",
        "version": "Latest",
        "installation_source": "Homebrew",
        "justification": "Required for current engineering work.",
    })
    request_id = created.json()["id"]
    first = client.post(f"/api/requests/{request_id}/assess")
    assert first.json()["assessment"]["decision"] == "APPROVED"

    def newly_vulnerable_intelligence(software_name, source, version):
        return {
            "status": "VERIFIED",
            "official_source": True,
            "evidence": ["NVD returned a new CVE candidate."],
            "vulnerability_status": "AVAILABLE",
            "vulnerabilities": [{"id": "CVE-2026-5678", "cvss": 9.0}],
        }

    monkeypatch.setattr(
        assessment_service.intelligence,
        "verify",
        newly_vulnerable_intelligence,
    )
    refreshed = client.post(f"/api/requests/{request_id}/assess")
    assert refreshed.json()["assessment"]["decision"] == "MANUAL_REVIEW"
    audit = client.get(f"/api/requests/{request_id}/audit").json()
    assert [entry["action"] for entry in audit] == ["ASSESSMENT_CREATED", "ASSESSMENT_REFRESHED"]
    assert audit[1]["previous_decision"] == "APPROVED"
    assert audit[1]["new_decision"] == "MANUAL_REVIEW"
