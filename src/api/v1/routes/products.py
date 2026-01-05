"""
Product routes.

Defines HTTP endpoints for product operations.
"""

from typing import Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Query, Depends

from src.api.v1.controllers.product_controller import ProductController
from src.api.v1.controllers.sku_controller import SKUController
from src.api.v1.schemas.product import (
    ProductCreateRequest,
    ProductResponse,
    ProductUpdateRequest,
)
from src.api.v1.schemas.sku import (
    SKUCreateRequest,
    SKUResponse,
)
from src.api.v1.schemas.common import PaginatedResponse
from src.api.dependencies import get_product_controller, get_sku_controller

router = APIRouter(
    prefix="/products",
    tags=["products"],
)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=201,
    summary="Create product",
    description="Create a new product",
)
async def create_product(
    request: ProductCreateRequest,
    controller: ProductController = Depends(get_product_controller),
) -> ProductResponse:
    """
    Create a new product.
    
    - **name**: Product name (required, unique within category, 1-255 characters)
    - **description**: Optional description (max 2000 characters)
    - **category_id**: Category UUID (required, category must exist)
    """
    return await controller.create_product(request)


@router.get(
    "",
    response_model=Dict,
    summary="List products",
    description="Get all products with optional filtering, search, and pagination",
)
async def list_products(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    category_id: Optional[UUID] = Query(None, description="Filter by category ID"),
    search: Optional[str] = Query(None, max_length=100, description="Search term (case-insensitive partial match on name)"),
    include_deleted: bool = Query(False, description="Include soft-deleted products"),
    controller: ProductController = Depends(get_product_controller),
) -> Dict:
    """
    List all products.
    
    Supports:
    - **Pagination**: page (>= 1), page_size (1-100, default: 20)
    - **Filtering**: category_id (filter by category)
    - **Search**: search (case-insensitive partial match on product name)
    - **Soft delete**: include_deleted (default: false)
    
    Returns paginated response with data and pagination metadata.
    """
    return await controller.list_products(
        category_id=category_id,
        search=search,
        page=page,
        page_size=page_size,
        include_deleted=include_deleted,
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get product",
    description="Get product by ID",
)
async def get_product(
    product_id: UUID,
    include_deleted: bool = Query(
        False,
        description="Include soft-deleted products",
    ),
    controller: ProductController = Depends(get_product_controller),
) -> ProductResponse:
    """
    Get a product by ID.
    
    - **product_id**: Product UUID
    """
    return await controller.get_product(product_id, include_deleted=include_deleted)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Update product",
    description="Update an existing product",
)
async def update_product(
    product_id: UUID,
    request: ProductUpdateRequest,
    controller: ProductController = Depends(get_product_controller),
) -> ProductResponse:
    """
    Update a product.
    
    - **product_id**: Product UUID
    - **name**: New product name (required, unique within category, 1-255 characters)
    - **description**: New description (optional, max 2000 characters)
    - **category_id**: New category UUID (required, category must exist)
    """
    return await controller.update_product(product_id, request)


@router.delete(
    "/{product_id}",
    status_code=204,
    summary="Delete product",
    description="Soft delete a product",
)
async def delete_product(
    product_id: UUID,
    controller: ProductController = Depends(get_product_controller),
):
    """
    Delete a product (soft delete).
    
    - **product_id**: Product UUID
    
    Note: Product cannot be deleted if it has SKUs.
    """
    return await controller.delete_product(product_id)


# Nested route for listing SKUs by product
@router.get(
    "/{product_id}/skus",
    response_model=List[SKUResponse],
    summary="List SKUs for product",
    description="Get all SKUs for a specific product",
)
async def list_skus_by_product(
    product_id: UUID,
    include_deleted: bool = Query(
        False,
        description="Include soft-deleted SKUs",
    ),
    sku_controller: SKUController = Depends(get_sku_controller),
) -> List[SKUResponse]:
    """
    List all SKUs for a product.
    
    - **product_id**: Product UUID (product must exist)
    
    Returns all active SKUs for the product by default.
    Set include_deleted=true to include soft-deleted SKUs.
    """
    return await sku_controller.list_skus_by_product(product_id, include_deleted=include_deleted)


# Nested route for creating SKU for a product
@router.post(
    "/{product_id}/skus",
    response_model=SKUResponse,
    status_code=201,
    summary="Create SKU for product",
    description="Create a new SKU for a product",
)
async def create_sku_for_product(
    product_id: UUID,
    request: SKUCreateRequest,
    sku_controller: SKUController = Depends(get_sku_controller),
) -> SKUResponse:
    """
    Create a new SKU for a product.
    
    - **product_id**: Product UUID (product must exist)
    - **sku_code**: SKU code (required, globally unique, 1-100 characters)
    - **price**: Price (required, must be > 0, max 2 decimal places)
    - **stock_quantity**: Current stock (default: 0, must be >= 0)
    - **reorder_level**: Reorder threshold (default: 0, must be >= 0)
    - **size**: Optional size variant (max 50 characters)
    - **color**: Optional color variant (max 50 characters)
    """
    return await sku_controller.create_sku(product_id, request)

