"""
SKU controller.

Handles HTTP requests for SKU endpoints.
Coordinates between API layer and service layer.
"""

from typing import List
from uuid import UUID

from fastapi import status
from fastapi.responses import Response

from src.application.services.sku_service import SKUService
from src.api.v1.schemas.sku import (
    SKUCreateRequest,
    SKUResponse,
    SKUUpdateRequest,
    SKUStockUpdateRequest,
)


class SKUController:
    """
    Controller for SKU endpoints.
    
    Responsibilities:
    - Handle HTTP requests
    - Validate request data (via Pydantic)
    - Call service layer
    - Format responses
    - Handle HTTP status codes
    """
    
    def __init__(self, sku_service: SKUService):
        """
        Initialize controller.
        
        Args:
            sku_service: SKU service instance
        """
        self._service = sku_service
    
    async def create_sku(
        self,
        product_id: UUID,
        request: SKUCreateRequest,
    ) -> SKUResponse:
        """
        Create a new SKU for a product.
        
        POST /api/v1/products/{product_id}/skus
        
        Args:
            product_id: Product UUID
            request: SKU creation request
        
        Returns:
            Created SKU response
        
        Raises:
            HTTPException: 404 if product not found, 409 if duplicate code, 400 if validation fails
        """
        sku = await self._service.create_sku(
            sku_code=request.sku_code,
            product_id=product_id,
            price=request.price,
            stock_quantity=request.stock_quantity,
            reorder_level=request.reorder_level,
            size=request.size,
            color=request.color,
        )
        return SKUResponse.from_entity(sku)
    
    async def get_sku(
        self,
        sku_id: UUID,
        include_deleted: bool = False,
    ) -> SKUResponse:
        """
        Get SKU by ID.
        
        GET /api/v1/skus/{id}
        
        Args:
            sku_id: SKU UUID
            include_deleted: Include soft-deleted SKUs
        
        Returns:
            SKU response
        
        Raises:
            HTTPException: 404 if not found
        """
        sku = await self._service.get_sku_by_id(
            id=sku_id,
            include_deleted=include_deleted,
        )
        return SKUResponse.from_entity(sku)
    
    async def list_skus_by_product(
        self,
        product_id: UUID,
        include_deleted: bool = False,
    ) -> List[SKUResponse]:
        """
        List all SKUs for a product.
        
        GET /api/v1/products/{product_id}/skus
        
        Args:
            product_id: Product UUID
            include_deleted: Include soft-deleted SKUs
        
        Returns:
            List of SKU responses
        
        Raises:
            HTTPException: 404 if product not found
        """
        skus = await self._service.list_skus_by_product(
            product_id=product_id,
            include_deleted=include_deleted,
        )
        return [SKUResponse.from_entity(sku) for sku in skus]
    
    async def update_sku(
        self,
        sku_id: UUID,
        request: SKUUpdateRequest,
    ) -> SKUResponse:
        """
        Update a SKU.
        
        PUT /api/v1/skus/{id}
        
        Args:
            sku_id: SKU UUID
            request: SKU update request
        
        Returns:
            Updated SKU response
        
        Raises:
            HTTPException: 404 if not found, 409 if duplicate code
        """
        sku = await self._service.update_sku(
            id=sku_id,
            sku_code=request.sku_code,
            price=request.price,
            stock_quantity=request.stock_quantity,
            reorder_level=request.reorder_level,
            size=request.size,
            color=request.color,
        )
        return SKUResponse.from_entity(sku)
    
    async def update_sku_stock(
        self,
        sku_id: UUID,
        request: SKUStockUpdateRequest,
    ) -> SKUResponse:
        """
        Update only the stock quantity of a SKU.
        
        PATCH /api/v1/skus/{id}/stock
        
        Args:
            sku_id: SKU UUID
            request: Stock update request
        
        Returns:
            Updated SKU response
        
        Raises:
            HTTPException: 404 if not found
        """
        sku = await self._service.update_sku_stock(
            id=sku_id,
            stock_quantity=request.stock_quantity,
        )
        return SKUResponse.from_entity(sku)
    
    async def delete_sku(
        self,
        sku_id: UUID,
    ) -> Response:
        """
        Delete a SKU (soft delete).
        
        DELETE /api/v1/skus/{id}
        
        Args:
            sku_id: SKU UUID
        
        Returns:
            204 No Content response
        
        Raises:
            HTTPException: 404 if not found
        """
        await self._service.delete_sku(id=sku_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

