from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AdmissionBase(BaseModel):
    patient_id: int
    admission_time: Optional[datetime] = None
    discharge_time: Optional[datetime] = None
    diagnosis: Optional[str] = None
    was_readmitted_within_30_days: Optional[bool] = False


class AdmissionCreate(AdmissionBase):
    pass


class AdmissionRead(AdmissionBase):
    id: int

    class Config:
        from_attributes = True