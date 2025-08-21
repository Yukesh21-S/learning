from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime


class Intervention(Base):
    __tablename__ = "interventions"

    id = Column(Integer, primary_key=True, index=True)
    risk_assessment_id = Column(Integer, ForeignKey("risk_assessments.id"), nullable=False, index=True)
    type = Column(String, nullable=False)
    description = Column(String, nullable=True)
    scheduled_time = Column(DateTime, nullable=True)
    completed = Column(Boolean, default=False)

    risk_assessment = relationship("RiskAssessment")