from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class SoftwareRequest(Base):
    __tablename__ = "software_requests"
    id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String(120), nullable=False)
    department = Column(String(80), nullable=False)
    software_name = Column(String(120), nullable=False)
    version = Column(String(80), nullable=False)
    installation_source = Column(String(200), nullable=False)
    justification = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    assessment = relationship("SecurityAssessment", back_populates="request", uselist=False)
    audit_logs = relationship("AuditLog", back_populates="request")
    overrides = relationship("ReviewerOverride", back_populates="request")

class SecurityAssessment(Base):
    __tablename__ = "security_assessments"
    id = Column(Integer, primary_key=True)
    request_id = Column(Integer, ForeignKey("software_requests.id"), unique=True, nullable=False)
    risk_score = Column(Integer, nullable=False)
    risk_level = Column(String(20), nullable=False)
    decision = Column(String(20), nullable=False)
    findings = Column(JSON, nullable=False)
    evidence = Column(JSON, nullable=False)
    triggered_rules = Column(JSON, nullable=False)
    recommendation = Column(Text, nullable=False)
    assessed_at = Column(DateTime(timezone=True), server_default=func.now())
    request = relationship("SoftwareRequest", back_populates="assessment")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    request_id = Column(Integer, ForeignKey("software_requests.id"), nullable=False)
    action = Column(String(80), nullable=False)
    previous_decision = Column(String(20))
    new_decision = Column(String(20), nullable=False)
    actor = Column(String(120), nullable=False)
    reason = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    request = relationship("SoftwareRequest", back_populates="audit_logs")

class ReviewerOverride(Base):
    __tablename__ = "reviewer_overrides"
    id = Column(Integer, primary_key=True)
    request_id = Column(Integer, ForeignKey("software_requests.id"), nullable=False)
    reviewer_id = Column(String(120), nullable=False)
    original_decision = Column(String(20), nullable=False)
    updated_decision = Column(String(20), nullable=False)
    override_reason = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    request = relationship("SoftwareRequest", back_populates="overrides")
