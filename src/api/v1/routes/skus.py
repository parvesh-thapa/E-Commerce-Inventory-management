"""
SKU routes.

Defines HTTP endpoints for SKU operations.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Query, Depends

from src.api.v1.controllers.sku_controller import SKUController
from src.api.v1.schemas.sku import (
    SKUCreateRequest,
    SKUResponse,
    SKUUpdateRequest,
    SKUStockUpdateRequest,
)
from src.api.dependencies import get_sku_controller

router = APIRouter(
    prefix="/skus",
    tags=["skus"],
)




@router.get(
    "/{sku_id}",
    response_model=SKUResponse,
    summary="Get SKU",
    description="Get SKU by ID",
)
async def get_sku(
    sku_id: UUID,
    include_deleted: bool = Query(
        False,
        description="Include soft-deleted SKUs",
    ),
    controller: SKUController = Depends(get_sku_controller),
) -> SKUResponse:
    """
    Get a SKU by ID.
    
    - **sku_id**: SKU UUID
    """
    return await controller.get_sku(sku_id, include_deleted=include_deleted)


@router.put(
    "/{sku_id}",
    response_model=SKUResponse,
    summary="Update SKU",
    description="Update an existing SKU",
)
async def update_sku(
    sku_id: UUID,
    request: SKUUpdateRequest,
    controller: SKUController = Depends(get_sku_controller),
) -> SKUResponse:
    """
    Update a SKU.
    
    - **sku_id**: SKU UUID
    - **sku_code**: New SKU code (required, globally unique, 1-100 characters)
    - **price**: New price (required, must be > 0, max 2 decimal places)
    - **stock_quantity**: New stock quantity (required, must be >= 0)
    - **reorder_level**: New reorder level (required, must be >= 0)
    - **size**: New size variant (optional, max 50 characters)
    - **color**: New color variant (optional, max 50 characters)
    """
    return await controller.update_sku(sku_id, request)


@router.patch(
    "/{sku_id}/stock",
    response_model=SKUResponse,
    summary="Update SKU stock",
    description="Update only the stock quantity of a SKU",
)
async def update_sku_stock(
    sku_id: UUID,
    request: SKUStockUpdateRequest,
    controller: SKUController = Depends(get_sku_controller),
) -> SKUResponse:
    """
    Update only the stock quantity of a SKU.
    
    - **sku_id**: SKU UUID
    - **stock_quantity**: New stock quantity (required, must be >= 0)
    
    This is a convenience endpoint for frequent stock updates.
    """
    return await controller.update_sku_stock(sku_id, request)


@router.delete(
    "/{sku_id}",
    status_code=204,
    summary="Delete SKU",
    description="Soft delete a SKU",
)
async def delete_sku(
    sku_id: UUID,
    controller: SKUController = Depends(get_sku_controller),
):
    """
    Delete a SKU (soft delete).
    
    - **sku_id**: SKU UUID
    """
    return await controller.delete_sku(sku_id)


# Route for listing SKUs by product (nested under products)
@router.get(
    "/products/{product_id}/skus",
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
    controller: SKUController = Depends(get_sku_controller),
) -> List[SKUResponse]:
    """
    List all SKUs for a product.
    
    - **product_id**: Product UUID (product must exist)
    
    Returns all active SKUs for the product by default.
    Set include_deleted=true to include soft-deleted SKUs.
    """
    return await controller.list_skus_by_product(product_id, include_deleted=include_deleted)

