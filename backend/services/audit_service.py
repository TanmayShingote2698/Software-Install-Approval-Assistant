from ..models import AuditLog, ReviewerOverride

class AuditService:
    @staticmethod
    def record(db, request_id, action, previous, new, actor, reason=None):
        log = AuditLog(
            request_id=request_id,
            action=action,
            previous_decision=previous,
            new_decision=new,
            actor=actor,
            reason=reason,
        )
        db.add(log)
        return log
