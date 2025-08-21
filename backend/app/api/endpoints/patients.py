from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.patient import PatientCreate, PatientRead
from app.crud import patient as patient_crud

router = APIRouter()


@router.post("/", response_model=PatientRead)
def create_patient(patient_in: PatientCreate, db: Session = Depends(get_db)):
    return patient_crud.create_patient(db, patient_in)


@router.get("/", response_model=List[PatientRead])
def list_patients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return patient_crud.list_patients(db, skip=skip, limit=limit)