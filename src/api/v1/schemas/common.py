"""
Common API schemas.

Shared schemas used across multiple endpoints.
"""

from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginationMeta(BaseModel):
    """Pagination metadata."""
    
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""
    
    data: List[T]
    pagination: PaginationMeta


class ErrorDetail(BaseModel):
    """Error detail information."""
    
    code: str
    message: str
    details: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Standard error response format."""
    
    error: ErrorDetail

