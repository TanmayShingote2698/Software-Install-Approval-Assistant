import json
from types import SimpleNamespace
from backend.services.policy_engine import PolicyEngine

with open("config/security_policy.json", "r", encoding="utf-8") as handle:
    POLICY = json.load(handle)

def test_banned_software_is_rejected_even_at_low_score():
    req = SimpleNamespace(software_name="Tor Browser", version="Latest", installation_source="Homebrew", department="Marketing", justification="Research")
    result = PolicyEngine(POLICY).decide(req, {"risk_score": 0})
    assert result["decision"] == "REJECTED"
    assert "BANNED_SOFTWARE" in result["policy_rules_triggered"]

def test_unknown_software_requires_review():
    req = SimpleNamespace(software_name="Obscure Utility", version="1.0", installation_source="example.com", department="Engineering", justification="Internal build tool.")
    result = PolicyEngine(POLICY).decide(req, {"risk_score": 30})
    assert result["decision"] == "MANUAL_REVIEW"
