from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.risk_assessment import RiskAssessmentCreate, RiskAssessmentRead
from app.crud import risk_assessment as risk_crud
from app.ml.prediction import predict_readmission_risk

router = APIRouter()


@router.post("/", response_model=RiskAssessmentRead)
def create_risk_assessment(risk_in: RiskAssessmentCreate, db: Session = Depends(get_db)):
    return risk_crud.create_risk_assessment(db, risk_in)


@router.get("/", response_model=List[RiskAssessmentRead])
def list_risk_assessments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return risk_crud.list_risk_assessments(db, skip=skip, limit=limit)


@router.post("/predict/{admission_id}")
def predict(admission_id: int):
    score = predict_readmission_risk(admission_id)
    return {"admission_id": admission_id, "risk_score": score}