from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import SoftwareRequest, SecurityAssessment
from ..schemas import SoftwareRequestCreate
from ..utils.validators import normalize_name
from ..models import AuditLog

router = APIRouter(prefix="/api/requests", tags=["requests"])

def request_dict(req):
    result = {
        "id": req.id,
        "employee_name": req.employee_name,
        "department": req.department,
        "software_name": req.software_name,
        "version": req.version,
        "installation_source": req.installation_source,
        "justification": req.justification,
        "created_at": req.created_at,
    }
    if req.assessment:
        a = req.assessment
        result["assessment"] = {
            "risk_score": a.risk_score,
            "risk_level": a.risk_level,
            "decision": a.decision,
            "reasons": a.findings,
            "evidence": a.evidence,
            "policy_rules_triggered": a.triggered_rules,
            "recommendation": a.recommendation,
            "findings": a.findings,
        }
    return result

@router.post("", status_code=201)
def create_request(payload: SoftwareRequestCreate, db: Session = Depends(get_db)):
    req = SoftwareRequest(
        employee_name=normalize_name(payload.employee_name),
        department=payload.department,
        software_name=normalize_name(payload.software_name),
        version=normalize_name(payload.version),
        installation_source=normalize_name(payload.installation_source),
        justification=payload.justification.strip(),
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return request_dict(req)

@router.get("")
def list_requests(
    search: str = "",
    department: str = "",
    decision: str = "",
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(SoftwareRequest)
    if search:
        query = query.filter(SoftwareRequest.software_name.ilike(f"%{search}%"))
    if department:
        query = query.filter(SoftwareRequest.department == department)
    if decision:
        query = query.join(SecurityAssessment).filter(SecurityAssessment.decision == decision)
    items = query.order_by(SoftwareRequest.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return [request_dict(item) for item in items]

@router.get("/{request_id}")
def get_request(request_id: int, db: Session = Depends(get_db)):
    req = db.query(SoftwareRequest).filter(SoftwareRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    return request_dict(req)

@router.post("/{request_id}/assess")
def assess_request(request_id: int, db: Session = Depends(get_db)):
    req = db.query(SoftwareRequest).filter(SoftwareRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    try:
        assessment = req.assessment
        previous_decision = assessment.decision if assessment else None
        if assessment:
            db.delete(assessment)
            db.flush()
        import sys
        sys.path.insert(0, ".")
        from backend.main import get_assessment_service
        result = get_assessment_service().assess(req)
        assessment = SecurityAssessment(
            request_id=req.id,
            risk_score=result["risk_score"],
            risk_level=result["risk_level"],
            decision=result["decision"],
            findings=result["findings"] + result["reasons"],
            evidence=result["evidence"],
            triggered_rules=result["policy_rules_triggered"],
            recommendation=result["recommendation"],
        )
        db.add(assessment)
        from ..services.audit_service import AuditService
        action = "ASSESSMENT_REFRESHED" if previous_decision else "ASSESSMENT_CREATED"
        AuditService.record(
            db,
            req.id,
            action,
            previous_decision,
            result["decision"],
            "deterministic-engine",
        )
        db.commit()
        db.refresh(req)
        return request_dict(req)
    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Assessment failed safely: {exc.__class__.__name__}")

@router.get("/{request_id}/audit")
def request_audit(request_id: int, db: Session = Depends(get_db)):
    req = db.query(SoftwareRequest).filter(SoftwareRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    logs = (
        db.query(AuditLog)
        .filter(AuditLog.request_id == request_id)
        .order_by(AuditLog.timestamp.asc(), AuditLog.id.asc())
        .all()
    )
    return [{
        "id": l.id,
        "action": l.action,
        "previous_decision": l.previous_decision,
        "new_decision": l.new_decision,
        "actor": l.actor,
        "reason": l.reason,
        "timestamp": l.timestamp,
    } for l in logs]
