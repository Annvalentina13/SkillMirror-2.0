
from app.core.config import get_settings

from app.modules.system.schemas import (
    HealthResponse,
    SystemInfoResponse
)


def get_health_status() -> HealthResponse:

    return HealthResponse(
        status="healthy"
    )


def get_system_info() -> SystemInfoResponse:

    settings = get_settings()

    return SystemInfoResponse(
        application=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        status="running"
    )
