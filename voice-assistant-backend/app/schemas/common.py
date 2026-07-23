"""Common response schemas used across all API endpoints."""

from typing import Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard API envelope wrapping all successful responses."""

    success: bool = True
    message: str = "OK"
    data: Optional[T] = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response for collection endpoints."""

    items: list[T]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool


class ErrorDetail(BaseModel):
    """Structured error detail for validation failures."""

    field: Optional[str] = None
    message: str
    code: str


class ErrorResponse(BaseModel):
    """Standard error envelope."""

    success: bool = False
    message: str
    errors: list[ErrorDetail] = []
