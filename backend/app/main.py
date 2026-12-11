
from fastapi import FastAPI

from app.core.config import get_settings
from app.api.v1.router import api_router

from app.modules.system.schemas import (
    HealthResponse,
    SystemInfoResponse
)

from app.modules.system.service import (
    get_health_status,
    get_system_info
)

from app.api.auth import router as auth_router

from app.api.careers import router as career_router

from app.api.opportunities import (
    router as opportunity_router,
)

from app.api.market import (
    router as market_router,
)

from app.api.learning import router as learning_router

from app.api.assessment import router as assessment_router
from app.api.interview import router as interview_router

from app.api.copilot import router as copilot_router

from app.api.portfolio import router as portfolio_router

from app.api.applications import router as applications_router

settings = get_settings()


app = FastAPI(
    title=f"{settings.app_name} API",
    description=(
        "Explainable AI-powered career "
        "intelligence platform"
    ),
    version=settings.app_version,
    debug=settings.app_debug
)

app.include_router(
    auth_router,
    prefix="/api/v1",
)


app.include_router(
    api_router,
    prefix="/api/v1"
)

app.include_router(
    career_router,
    prefix="/api/v1",
)

app.include_router(
    opportunity_router,
    prefix="/api/v1",
)

app.include_router(
    market_router,
    prefix="/api/v1",
)

app.include_router(
    learning_router,
    prefix="/api/v1",
)

app.include_router(
    assessment_router,
    prefix="/api/v1",
)

app.include_router(
    interview_router,
    prefix="/api/v1",
)

app.include_router(
    copilot_router,
    prefix="/api/v1",
)

app.include_router(
    portfolio_router,
    prefix="/api/v1",
)

app.include_router(
    applications_router,
    prefix="/api/v1",
)

@app.get(
    "/",
    response_model=SystemInfoResponse,
    tags=["System"]
)
def root():
    return get_system_info()


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"]
)
def health():
    return get_health_status()
