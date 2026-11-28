import httpx
import json
from types import SimpleNamespace

from backend.services.software_intelligence import SoftwareIntelligence
from backend.services.risk_engine import RiskEngine
from backend.services.policy_engine import PolicyEngine


def policy():
    with open("config/security_policy.json", "r", encoding="utf-8") as handle:
        return json.load(handle)


def test_nvd_cvss_candidates_are_reported_and_quantified(monkeypatch):
    calls = []

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "totalResults": 2,
                "vulnerabilities": [
                    {
                        "cve": {
                            "id": "CVE-2026-1234",
                            "lastModified": "2026-11-01T00:00:00.000",
                            "descriptions": [{"lang": "en", "value": "Candidate vulnerability."}],
                            "metrics": {
                                "cvssMetricV31": [{
                                    "cvssData": {"baseScore": 8.5},
                                }],
                            },
                            "configurations": [{
                                "nodes": [{
                                    "cpeMatch": [{
                                        "criteria": "cpe:2.3:a:microsoft:visual_studio_code:1.2.3:*:*:*:*:*:*:*",
                                    }],
                                }],
                            }],
                        },
                    },
                    {
                        "cve": {
                            "id": "CVE-2026-5678",
                            "metrics": {
                                "cvssMetricV31": [{
                                    "cvssData": {"baseScore": 10.0},
                                }],
                            },
                            "configurations": [{
                                "nodes": [{
                                    "cpeMatch": [{
                                        "criteria": "cpe:2.3:a:microsoft:visual_studio:2022:*:*:*:*:*:*:*",
                                    }],
                                }],
                            }],
                        },
                    },
                ],
            }

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return Response()

    monkeypatch.setattr("backend.services.software_intelligence.httpx.get", fake_get)
    intelligence = SoftwareIntelligence(policy()).verify("Visual Studio Code", "Homebrew", "1.2.3")

    assert calls[0][1]["params"]["keywordSearch"] == "visual studio code"
    assert intelligence["vulnerability_status"] == "AVAILABLE"
    assert len(intelligence["vulnerabilities"]) == 1
    assert intelligence["vulnerabilities"][0]["id"] == "CVE-2026-1234"
    assert "do not confirm package or version applicability" in " ".join(intelligence["evidence"])

    request = SimpleNamespace(
        software_name="Visual Studio Code",
        version="1.2.3",
        installation_source="Homebrew",
        department="Engineering",
        justification="Required for software development.",
    )
    assessment = RiskEngine(policy()).calculate(request, intelligence)
    assert assessment["risk_factors"]["known_vulnerability"] == 34
    assert assessment["risk_score"] == 34
    assert any("maximum CVSS score of 8.5" in finding for finding in assessment["findings"])
    decision = PolicyEngine(policy()).decide(request, assessment)
    assert decision["decision"] == "MANUAL_REVIEW"
    assert "NVD_VULNERABILITY_CANDIDATE" in decision["policy_rules_triggered"]


def test_nvd_failure_is_reported_and_requires_review(monkeypatch):
    def fail_get(*args, **kwargs):
        raise httpx.TimeoutException("NVD timed out")

    monkeypatch.setattr("backend.services.software_intelligence.httpx.get", fail_get)
    intelligence = SoftwareIntelligence(policy()).verify("Visual Studio Code", "Homebrew")
    request = SimpleNamespace(
        software_name="Visual Studio Code",
        version="Latest",
        installation_source="Homebrew",
        department="Engineering",
        justification="Required for software development.",
    )

    result = RiskEngine(policy()).calculate(request, intelligence)

    assert intelligence["vulnerability_status"] == "UNAVAILABLE"
    assert result["risk_factors"]["external_intelligence_unavailable"] == 10
    assert result["risk_score"] == 10
    assert any("human review is required" in finding for finding in result["findings"])


def test_unregistered_software_is_not_sent_to_nvd(monkeypatch):
    def should_not_call(*args, **kwargs):
        raise AssertionError("Unregistered software must not be sent to NVD")

    monkeypatch.setattr("backend.services.software_intelligence.httpx.get", should_not_call)
    intelligence = SoftwareIntelligence(policy()).verify("Internal Build Tool", "Homebrew", "Build-42")

    assert intelligence["vulnerability_status"] == "NOT_CONFIGURED"
    assert any("lookup was skipped" in evidence for evidence in intelligence["evidence"])
