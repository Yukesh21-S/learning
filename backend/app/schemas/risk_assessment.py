from pydantic import BaseModel
from datetime import datetime


class RiskAssessmentBase(BaseModel):
    admission_id: int
    model_version: str
    risk_score: float


class RiskAssessmentCreate(RiskAssessmentBase):
    pass


class RiskAssessmentRead(RiskAssessmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True