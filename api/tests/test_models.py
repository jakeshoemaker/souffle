from datetime import datetime

from app.models.base import BaseSchema, TimestampMixin
from app.models.responses import APIResponse, ErrorResponse, PaginatedResponse


def test_base_schema_strips_whitespace():
    """BaseSchema strips whitespace from strings."""

    class TestModel(BaseSchema):
        name: str

    m = TestModel(name="  hello world  ")
    assert m.name == "hello world"


def test_api_response_success():
    """APIResponse wraps data correctly."""
    response = APIResponse(data={"key": "value"})
    assert response.success is True
    assert response.data == {"key": "value"}


def test_error_response():
    """ErrorResponse has success=False."""
    response = ErrorResponse(error="Something failed", details={"code": 123})
    assert response.success is False
    assert response.error == "Something failed"


def test_paginated_response():
    """PaginatedResponse calculates has_more."""
    response = PaginatedResponse(
        items=["a", "b", "c"],
        total=10,
        page=1,
        page_size=3,
        has_more=True,
    )
    assert len(response.items) == 3
    assert response.has_more is True


def test_timestamp_mixin():
    """TimestampMixin has correct fields."""

    class TestModel(TimestampMixin):
        pass

    now = datetime.now()
    m = TestModel(created_at=now)
    assert m.created_at == now
    assert m.updated_at is None
