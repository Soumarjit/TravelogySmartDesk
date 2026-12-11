
from fastapi import FastAPI
from mangum import Mangum

from app.api.sync import router as sync_router
from app.api.management import router as management_router

app = FastAPI(
    title="Travelogy SmartDesk API",
    version="0.1.0",
    description="Backend API for Travelogy SmartDesk",
)

app.include_router(sync_router)
app.include_router(management_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "travelogy-smartdesk-api",
    }


handler = Mangum(app)
