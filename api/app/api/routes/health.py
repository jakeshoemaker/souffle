from fastapi import APIRouter, Depends

from app.api.deps import get_settings_dep
from app.core.settings import Settings
from app.models.responses import APIResponse

router = APIRouter()


@router.get("/", response_model=APIResponse[dict])
async def health_check(settings: Settings = Depends(get_settings_dep)) -> APIResponse:
    """Basic health check."""
    return APIResponse(
        data={
            "status": "healthy",
            "version": settings.app_version,
            "environment": settings.environment,
        }
    )


@router.get("/ready", response_model=APIResponse[dict])
async def readiness_check() -> APIResponse:
    """Readiness check for orchestration systems."""
    return APIResponse(data={"ready": True})
