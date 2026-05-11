from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exceptions import NotFoundError, SouffleAPIError
from app.middleware.exception_handler import ExceptionHandlerMiddleware
from app.middleware.request_logger import RequestLoggerMiddleware


def create_middleware_app():
    """App with middleware for testing."""
    app = FastAPI()
    app.add_middleware(ExceptionHandlerMiddleware)
    app.add_middleware(RequestLoggerMiddleware)

    @app.get("/ok")
    async def ok():
        return {"status": "ok"}

    @app.get("/not-found")
    async def not_found():
        raise NotFoundError("Item", "123")

    @app.get("/error")
    async def error():
        raise SouffleAPIError("Custom error", status_code=418)

    @app.get("/unhandled")
    async def unhandled():
        raise ValueError("Unexpected!")

    return app


def test_request_logger_adds_request_id():
    """Request logger adds X-Request-ID header."""
    app = create_middleware_app()
    client = TestClient(app)
    response = client.get("/ok")
    assert "X-Request-ID" in response.headers
    assert len(response.headers["X-Request-ID"]) == 8


def test_exception_handler_souffle_error():
    """Exception handler catches SouffleAPIError."""
    app = create_middleware_app()
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/not-found")
    assert response.status_code == 404
    data = response.json()
    assert data["success"] is False
    assert "not found" in data["error"]


def test_exception_handler_custom_status():
    """Exception handler respects custom status code."""
    app = create_middleware_app()
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/error")
    assert response.status_code == 418


def test_exception_handler_unhandled():
    """Exception handler catches unhandled exceptions."""
    app = create_middleware_app()
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/unhandled")
    assert response.status_code == 500
    data = response.json()
    assert data["success"] is False
    assert data["error"] == "Internal server error"
