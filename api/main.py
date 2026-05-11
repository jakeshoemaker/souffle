from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import get_deps
from app.api.router import api_router
from app.core.logging import setup_logging
from app.core.settings import get_settings
from app.db.base import dispose_engine, init_engine
from app.middleware.exception_handler import ExceptionHandlerMiddleware
from app.middleware.request_logger import RequestLoggerMiddleware


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Application lifespan - startup and shutdown."""
    setup_logging()
    settings = get_settings()
    init_engine(settings.database_url, echo=settings.database_echo)
    yield
    await dispose_engine()
    await get_deps().close()


def generate_operation_id(route: APIRoute) -> str:
    return route.name


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
        generate_unique_id_function=generate_operation_id,
    )

    # Middleware (order matters - first added = outermost)
    app.add_middleware(ExceptionHandlerMiddleware)
    app.add_middleware(RequestLoggerMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(api_router, prefix=settings.api_prefix)

    # Root health endpoint (no prefix)
    @app.get("/")
    async def root() -> dict:
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "health": "OK",
        }

    return app


app = create_app()
