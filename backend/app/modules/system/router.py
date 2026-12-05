
from fastapi import APIRouter

from app.modules.system.schemas import (
    HealthResponse,
    SystemInfoResponse
)

from app.modules.system.service import (
    get_health_status,
    get_system_info
)


router = APIRouter(
    prefix="/system",
    tags=["System"]
)


@router.get(
    "/health",
    response_model=HealthResponse
)
def health():
    return get_health_status()


@router.get(
    "/info",
    response_model=SystemInfoResponse
)
def system_info():
    return get_system_info()
