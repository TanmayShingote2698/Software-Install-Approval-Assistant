from .software_intelligence import SoftwareIntelligence
from .risk_engine import RiskEngine
from .policy_engine import PolicyEngine

class AssessmentService:
    def __init__(self, policy):
        self.intelligence = SoftwareIntelligence(policy)
        self.risk_engine = RiskEngine(policy)
        self.policy_engine = PolicyEngine(policy)

    def assess(self, request):
        intelligence = self.intelligence.verify(
            request.software_name,
            request.installation_source,
            request.version,
        )
        assessment = self.risk_engine.calculate(request, intelligence)
        policy_result = self.policy_engine.decide(request, assessment)
        return {
            "risk_score": assessment["risk_score"],
            "risk_level": assessment["risk_level"],
            "risk_factors": assessment["risk_factors"],
            "findings": assessment["findings"],
            "evidence": assessment["evidence"],
            "reasons": policy_result["reasons"],
            "policy_rules_triggered": policy_result["policy_rules_triggered"],
            "decision": policy_result["decision"],
            "recommendation": policy_result["recommendation"],
        }
