from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import SoftwareRequest, SecurityAssessment

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    total = db.query(func.count(SoftwareRequest.id)).scalar() or 0
    approved = db.query(func.count(SecurityAssessment.id)).filter(SecurityAssessment.decision == "APPROVED").scalar() or 0
    rejected = db.query(func.count(SecurityAssessment.id)).filter(SecurityAssessment.decision == "REJECTED").scalar() or 0
    pending = db.query(func.count(SecurityAssessment.id)).filter(SecurityAssessment.decision == "MANUAL_REVIEW").scalar() or 0
    average = db.query(func.avg(SecurityAssessment.risk_score)).scalar()
    recent = db.query(SoftwareRequest).order_by(SoftwareRequest.created_at.desc()).limit(10).all()
    return {
        "total_requests": total,
        "approved": approved,
        "rejected": rejected,
        "pending": pending,
        "average_risk_score": round(float(average or 0), 1),
        "recent_requests": [{
            "id": r.id,
            "software_name": r.software_name,
            "department": r.department,
            "decision": r.assessment.decision if r.assessment else None,
            "risk_score": r.assessment.risk_score if r.assessment else None,
        } for r in recent],
    }
