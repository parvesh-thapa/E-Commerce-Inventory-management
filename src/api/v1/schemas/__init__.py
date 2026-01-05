"""API schemas (DTOs)"""

from .category import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
)
from .product import (
    ProductCreateRequest,
    ProductResponse,
    ProductUpdateRequest,
)
from .sku import (
    SKUCreateRequest,
    SKUResponse,
    SKUUpdateRequest,
    SKUStockUpdateRequest,
)
from .common import (
    ErrorDetail,
    ErrorResponse,
    PaginatedResponse,
    PaginationMeta,
)

__all__ = [
    "CategoryCreateRequest",
    "CategoryUpdateRequest",
    "CategoryResponse",
    "ProductCreateRequest",
    "ProductUpdateRequest",
    "ProductResponse",
    "SKUCreateRequest",
    "SKUUpdateRequest",
    "SKUStockUpdateRequest",
    "SKUResponse",
    "ErrorDetail",
    "ErrorResponse",
    "PaginatedResponse",
    "PaginationMeta",
]
