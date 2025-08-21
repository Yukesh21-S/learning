from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.admission import Admission
from app.schemas.admission import AdmissionCreate


def create_admission(db: Session, admission_in: AdmissionCreate) -> Admission:
    admission = Admission(
        patient_id=admission_in.patient_id,
        admission_time=admission_in.admission_time,
        discharge_time=admission_in.discharge_time,
        diagnosis=admission_in.diagnosis,
        was_readmitted_within_30_days=admission_in.was_readmitted_within_30_days,
    )
    db.add(admission)
    db.commit()
    db.refresh(admission)
    return admission


def get_admission_by_id(db: Session, admission_id: int) -> Optional[Admission]:
    return db.query(Admission).filter(Admission.id == admission_id).first()


def list_admissions(db: Session, skip: int = 0, limit: int = 100) -> List[Admission]:
    return db.query(Admission).offset(skip).limit(limit).all()