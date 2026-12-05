
from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["healthy"]


class SystemInfoResponse(BaseModel):
    application: str
    version: str
    environment: str
    status: Literal["running"]
