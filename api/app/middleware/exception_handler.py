import traceback
from collections.abc import Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.exceptions import SouffleAPIError
from app.core.logging import get_logger
from app.models.responses import ErrorResponse

logger = get_logger(__name__)


class ExceptionHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)
        except SouffleAPIError as e:
            logger.warning(
                "API error: %s | status=%d | details=%s",
                e.message,
                e.status_code,
                e.details,
            )
            return JSONResponse(
                status_code=e.status_code,
                content=ErrorResponse(
                    error=e.message,
                    details=e.details,
                    request_id=getattr(request.state, "request_id", None),
                ).model_dump(),
            )
        except Exception as e:
            logger.error("Unhandled exception: %s\n%s", str(e), traceback.format_exc())
            return JSONResponse(
                status_code=500,
                content=ErrorResponse(
                    error="Internal server error",
                    request_id=getattr(request.state, "request_id", None),
                ).model_dump(),
            )
