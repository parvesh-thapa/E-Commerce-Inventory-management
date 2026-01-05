"""
Global error handler middleware.

Handles exceptions and converts them to appropriate HTTP responses.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from src.domain.exceptions import (
    DomainException,
    CategoryNotFoundException,
    DuplicateCategoryNameException,
    ProductNotFoundException,
    DuplicateProductNameException,
    SKUNotFoundException,
    DuplicateSKUCodeException,
)
from src.api.v1.schemas.common import ErrorResponse, ErrorDetail


async def domain_exception_handler(
    request: Request,
    exc: DomainException,
) -> JSONResponse:
    """
    Handle domain exceptions.
    
    Converts domain exceptions to appropriate HTTP status codes
    and error responses.
    """
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "DOMAIN_ERROR"
    
    # Map specific domain exceptions to HTTP status codes
    if isinstance(exc, CategoryNotFoundException):
        status_code = status.HTTP_404_NOT_FOUND
        error_code = "CATEGORY_NOT_FOUND"
    elif isinstance(exc, DuplicateCategoryNameException):
        status_code = status.HTTP_409_CONFLICT
        error_code = "DUPLICATE_CATEGORY_NAME"
    elif isinstance(exc, ProductNotFoundException):
        status_code = status.HTTP_404_NOT_FOUND
        error_code = "PRODUCT_NOT_FOUND"
    elif isinstance(exc, DuplicateProductNameException):
        status_code = status.HTTP_409_CONFLICT
        error_code = "DUPLICATE_PRODUCT_NAME"
    elif isinstance(exc, SKUNotFoundException):
        status_code = status.HTTP_404_NOT_FOUND
        error_code = "SKU_NOT_FOUND"
    elif isinstance(exc, DuplicateSKUCodeException):
        status_code = status.HTTP_409_CONFLICT
        error_code = "DUPLICATE_SKU_CODE"
    
    error_response = ErrorResponse(
        error=ErrorDetail(
            code=error_code,
            message=str(exc),
            details=getattr(exc, "__dict__", {}),
        )
    )
    
    return JSONResponse(
        status_code=status_code,
        content=error_response.dict(),
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """
    Handle Pydantic validation errors.
    
    Formats validation errors in a consistent way.
    """
    errors = {}
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        errors[field] = error["msg"]
    
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="VALIDATION_ERROR",
            message="Request validation failed",
            details=errors,
        )
    )
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response.dict(),
    )


async def value_error_handler(
    request: Request,
    exc: ValueError,
) -> JSONResponse:
    """
    Handle ValueError exceptions (from domain entity validation).
    
    These typically come from entity validation (e.g., empty name).
    """
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="VALIDATION_ERROR",
            message=str(exc),
            details=None,
        )
    )
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response.dict(),
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """
    Handle unexpected exceptions.
    
    Logs the error and returns a generic 500 response.
    """
    # In production, log the full exception with stack trace
    # logger.exception("Unexpected error", exc_info=exc)
    
    # Always show error details for debugging (can be restricted in production)
    import os
    import traceback
    
    error_message = str(exc)
    error_details = {
        "exception_type": type(exc).__name__,
        "exception_message": str(exc),
    }
    
    # In debug mode, include full traceback
    is_debug = os.getenv("DEBUG", "False").lower() == "true"
    if is_debug:
        error_details["traceback"] = traceback.format_exc()
    
    # Print to console for debugging
    print(f"\n{'='*60}")
    print(f"ERROR: {type(exc).__name__}")
    print(f"{'='*60}")
    print(f"Message: {exc}")
    if is_debug:
        traceback.print_exc()
    print(f"{'='*60}\n")
    
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="INTERNAL_SERVER_ERROR",
            message=error_message,
            details=error_details,
        )
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.dict(),
    )

