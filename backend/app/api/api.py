from fastapi import APIRouter
from app.api.endpoints import patients, admissions, risk_assessments, interventions

api_router = APIRouter()

api_router.include_router(patients.router, prefix="/patients", tags=["patients"])
api_router.include_router(admissions.router, prefix="/admissions", tags=["admissions"])
api_router.include_router(risk_assessments.router, prefix="/risk-assessments", tags=["risk_assessments"])
api_router.include_router(interventions.router, prefix="/interventions", tags=["interventions"])