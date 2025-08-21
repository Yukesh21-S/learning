from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    app_name: str = Field(default="Readmission Risk API")
    environment: str = Field(default="development")
    database_url: str = Field(default="sqlite:///./data.db")
    echo_sql: bool = Field(default=False)

    model_path: str = Field(default="app/ml/models/readmission_model.pkl")
    model_version: str = Field(default="v1")

    # Data sources (can be overridden via env vars)
    cms_provider_data_url: Optional[str] = None
    mimic_demo_url: Optional[str] = None
    uci_heart_disease_url: Optional[str] = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()