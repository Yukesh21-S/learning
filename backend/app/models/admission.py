from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime


class Admission(Base):
    __tablename__ = "admissions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    admission_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    discharge_time = Column(DateTime, nullable=True)
    diagnosis = Column(String, nullable=True)
    was_readmitted_within_30_days = Column(Boolean, default=False, index=True)

    patient = relationship("Patient", back_populates="admissions")
    risk_assessments = relationship(
        "RiskAssessment", back_populates="admission", cascade="all, delete-orphan"
    )