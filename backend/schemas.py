from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime

DEPARTMENTS = ["Engineering", "Finance", "Sales", "HR", "Network Engineering", "Marketing"]

class SoftwareRequestCreate(BaseModel):
    employee_name: str = Field(min_length=2, max_length=120)
    department: str
    software_name: str = Field(min_length=2, max_length=120)
    version: str = Field(min_length=1, max_length=80)
    installation_source: str = Field(min_length=2, max_length=200)
    justification: str = Field(min_length=10, max_length=2000)

    @field_validator("employee_name", "software_name", "version", "installation_source", "justification")
    @classmethod
    def reject_control_chars(cls, value: str):
        if any(ord(ch) < 32 and ch not in "\t" for ch in value):
            raise ValueError("Control characters are not allowed")
        return value.strip()

    @field_validator("department")
    @classmethod
    def valid_department(cls, value: str):
        if value not in DEPARTMENTS:
            raise ValueError("Unsupported department")
        return value

class AssessmentSchema(BaseModel):
    risk_score: int = Field(ge=0, le=100)
    risk_level: str
    reasons: List[str]
    evidence: List[str]
    policy_rules_triggered: List[str]
    decision: str
    recommendation: str
    findings: List[str]

class RequestResponse(SoftwareRequestCreate):
    id: int
    created_at: datetime
    assessment: Optional[AssessmentSchema] = None

class OverrideCreate(BaseModel):
    reviewer_id: str = Field(min_length=2, max_length=120)
    updated_decision: str
    override_reason: str = Field(min_length=20, max_length=2000)
    reviewer_token: str = Field(min_length=1)

    @field_validator("reviewer_id")
    @classmethod
    def valid_reviewer_id(cls, value: str):
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Reviewer ID must contain at least 2 non-whitespace characters")
        return value

    @field_validator("override_reason")
    @classmethod
    def meaningful_override_reason(cls, value: str):
        value = value.strip()
        if len(value) < 20:
            raise ValueError("Override reason must contain at least 20 non-whitespace characters")
        return value

    @field_validator("updated_decision")
    @classmethod
    def valid_decision(cls, value: str):
        if value not in {"APPROVED", "REJECTED"}:
            raise ValueError("Override decision must be APPROVED or REJECTED")
        return value

class AuditSchema(BaseModel):
    id: int
    action: str
    previous_decision: Optional[str]
    new_decision: str
    actor: str
    reason: Optional[str]
    timestamp: datetime
