from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from app.config import settings
from app.api.api import api_router
from app.database import engine, Base


# Create DB tables on startup if not present
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, default_response_class=ORJSONResponse)


@app.get("/health")
def health_check():
    return {"status": "ok", "version": settings.model_version}


app.include_router(api_router, prefix="/api")