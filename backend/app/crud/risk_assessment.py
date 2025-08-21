from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.risk_assessment import RiskAssessment
from app.schemas.risk_assessment import RiskAssessmentCreate


def create_risk_assessment(db: Session, risk_in: RiskAssessmentCreate) -> RiskAssessment:
    risk = RiskAssessment(
        admission_id=risk_in.admission_id,
        model_version=risk_in.model_version,
        risk_score=risk_in.risk_score,
    )
    db.add(risk)
    db.commit()
    db.refresh(risk)
    return risk


def get_risk_assessment_by_id(db: Session, risk_id: int) -> Optional[RiskAssessment]:
    return db.query(RiskAssessment).filter(RiskAssessment.id == risk_id).first()


def list_risk_assessments(db: Session, skip: int = 0, limit: int = 100) -> List[RiskAssessment]:
    return db.query(RiskAssessment).offset(skip).limit(limit).all()