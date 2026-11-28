import json
from types import SimpleNamespace
from backend.services.risk_engine import RiskEngine

def policy():
    with open("config/security_policy.json", "r", encoding="utf-8") as handle:
        return json.load(handle)

def test_chrome_version_and_untrusted_source_add_risk():
    req = SimpleNamespace(software_name="Google Chrome", version="114", installation_source="example.com/download", department="Finance", justification="Vendor portal requires this exact browser version.")
    intel = {"official_source": False, "evidence": ["source unverified"]}
    result = RiskEngine(policy()).calculate(req, intel)
    assert result["risk_score"] >= 37
    assert result["risk_level"] in {"MEDIUM", "HIGH", "CRITICAL"}
