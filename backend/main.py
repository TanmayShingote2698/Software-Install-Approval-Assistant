import json
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from . import models
from .api.requests import router as requests_router
from .api.reviews import router as reviews_router
from .api.dashboard import router as dashboard_router
from .api.health import router as health_router
from .services.assessment_service import AssessmentService

def load_policy():
    path = os.getenv("SECURITY_POLICY_PATH", "config/security_policy.json")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            policy = json.load(handle)
        required = {
            "allowed_software",
            "restricted_software",
            "banned_software",
            "trusted_sources",
            "weights",
            "departments",
            "nvd_products",
        }
        if not required.issubset(policy):
            raise ValueError("Policy is missing required sections")
        if set(policy["weights"]) != {
            "untrusted_source",
            "outdated_version",
            "high_risk_capabilities",
            "department_mismatch",
            "suspicious_justification",
            "known_vulnerability",
            "external_intelligence_unavailable",
        }:
            raise ValueError("Policy has invalid risk weights")
        return policy
    except Exception as exc:
        raise RuntimeError(f"Failed to load security policy safely: {exc.__class__.__name__}") from exc

policy = load_policy()
assessment_service = AssessmentService(policy)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Software Install Approval Assistant",
    version="1.0.0",
    description="Deterministic software installation risk and policy assessment API.",
)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501"], allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["*"])
app.include_router(requests_router)
app.include_router(reviews_router)
app.include_router(dashboard_router)
app.include_router(health_router)

def get_assessment_service():
    return assessment_service
