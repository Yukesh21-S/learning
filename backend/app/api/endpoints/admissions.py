from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.admission import AdmissionCreate, AdmissionRead
from app.crud import admission as admission_crud

router = APIRouter()


@router.post("/", response_model=AdmissionRead)
def create_admission(admission_in: AdmissionCreate, db: Session = Depends(get_db)):
    return admission_crud.create_admission(db, admission_in)


@router.get("/", response_model=List[AdmissionRead])
def list_admissions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return admission_crud.list_admissions(db, skip=skip, limit=limit)