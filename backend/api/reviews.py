from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import SoftwareRequest, SecurityAssessment, ReviewerOverride
from ..schemas import OverrideCreate
from ..services.audit_service import AuditService
from ..utils.security import verify_reviewer_token

router = APIRouter(tags=["reviews"])

@router.get("/api/reviews/pending")
def pending(db: Session = Depends(get_db)):
    rows = db.query(SoftwareRequest).join(SecurityAssessment).filter(SecurityAssessment.decision == "MANUAL_REVIEW").order_by(SoftwareRequest.created_at.desc()).all()
    return [{
        "id": r.id,
        "employee_name": r.employee_name,
        "department": r.department,
        "software_name": r.software_name,
        "version": r.version,
        "installation_source": r.installation_source,
        "justification": r.justification,
        "assessment": {
            "risk_score": r.assessment.risk_score,
            "risk_level": r.assessment.risk_level,
            "decision": r.assessment.decision,
            "reasons": r.assessment.findings,
            "evidence": r.assessment.evidence,
            "policy_rules_triggered": r.assessment.triggered_rules,
            "recommendation": r.assessment.recommendation,
        },
    } for r in rows]

@router.post("/api/reviews/{request_id}/decision")
def override(request_id: int, payload: OverrideCreate, db: Session = Depends(get_db)):
    if not verify_reviewer_token(payload.reviewer_token):
        raise HTTPException(status_code=403, detail="Invalid reviewer credentials")
    req = db.query(SoftwareRequest).filter(SoftwareRequest.id == request_id).first()
    if not req or not req.assessment:
        raise HTTPException(status_code=404, detail="Request or assessment not found")
    original = req.assessment.decision
    override = ReviewerOverride(
        request_id=request_id,
        reviewer_id=payload.reviewer_id,
        original_decision=original,
        updated_decision=payload.updated_decision,
        override_reason=payload.override_reason.strip(),
    )
    db.add(override)
    req.assessment.decision = payload.updated_decision
    AuditService.record(db, request_id, "REVIEWER_OVERRIDE", original, payload.updated_decision, payload.reviewer_id, payload.override_reason.strip())
    db.commit()
    db.refresh(req)
    return {"request_id": request_id, "original_decision": original, "decision": payload.updated_decision}
