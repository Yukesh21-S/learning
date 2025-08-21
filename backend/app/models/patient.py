from sqlalchemy import Column, Integer, String, Date, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class SexEnum(str, enum.Enum):
    male = "M"
    female = "F"
    other = "O"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    mrn = Column(String, unique=True, index=True, nullable=False)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    date_of_birth = Column(Date, nullable=True)
    sex = Column(Enum(SexEnum), nullable=True)

    admissions = relationship("Admission", back_populates="patient", cascade="all, delete-orphan")