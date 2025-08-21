from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.patient import Patient
from app.schemas.patient import PatientCreate


def create_patient(db: Session, patient_in: PatientCreate) -> Patient:
    patient = Patient(
        mrn=patient_in.mrn,
        first_name=patient_in.first_name,
        last_name=patient_in.last_name,
        date_of_birth=patient_in.date_of_birth,
        sex=patient_in.sex,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def get_patient_by_id(db: Session, patient_id: int) -> Optional[Patient]:
    return db.query(Patient).filter(Patient.id == patient_id).first()


def get_patient_by_mrn(db: Session, mrn: str) -> Optional[Patient]:
    return db.query(Patient).filter(Patient.mrn == mrn).first()


def list_patients(db: Session, skip: int = 0, limit: int = 100) -> List[Patient]:
    return db.query(Patient).offset(skip).limit(limit).all()