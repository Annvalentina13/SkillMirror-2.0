
from fastapi import APIRouter

from app.modules.system.router import (
    router as system_router
)

from app.api.intelligence import router as intelligence_router

api_router = APIRouter()


api_router.include_router(system_router)
api_router.include_router(intelligence_router)
