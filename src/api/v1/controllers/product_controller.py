"""
Product controller.

Handles HTTP requests for product endpoints.
Coordinates between API layer and service layer.
"""

from typing import Dict, List, Optional
from uuid import UUID

from fastapi import status
from fastapi.responses import Response

from src.application.services.product_service import ProductService
from src.api.v1.schemas.product import (
    ProductCreateRequest,
    ProductResponse,
    ProductUpdateRequest,
)


class ProductController:
    """
    Controller for product endpoints.
    
    Responsibilities:
    - Handle HTTP requests
    - Validate request data (via Pydantic)
    - Call service layer
    - Format responses
    - Handle HTTP status codes
    """
    
    def __init__(self, product_service: ProductService):
        """
        Initialize controller.
        
        Args:
            product_service: Product service instance
        """
        self._service = product_service
    
    async def create_product(
        self,
        request: ProductCreateRequest,
    ) -> ProductResponse:
        """
        Create a new product.
        
        POST /api/v1/products
        
        Args:
            request: Product creation request
        
        Returns:
            Created product response
        
        Raises:
            HTTPException: 404 if category not found, 409 if duplicate name, 400 if validation fails
        """
        product = await self._service.create_product(
            name=request.name,
            category_id=request.category_id,
            description=request.description,
        )
        return ProductResponse.from_entity(product)
    
    async def get_product(
        self,
        product_id: UUID,
        include_deleted: bool = False,
    ) -> ProductResponse:
        """
        Get product by ID.
        
        GET /api/v1/products/{id}
        
        Args:
            product_id: Product UUID
            include_deleted: Include soft-deleted products
        
        Returns:
            Product response
        
        Raises:
            HTTPException: 404 if not found
        """
        product = await self._service.get_product_by_id(
            id=product_id,
            include_deleted=include_deleted,
        )
        return ProductResponse.from_entity(product)
    
    async def list_products(
        self,
        category_id: Optional[UUID] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
        include_deleted: bool = False,
    ) -> Dict:
        """
        List products with optional filtering, search, and pagination.
        
        GET /api/v1/products
        
        Args:
            category_id: Optional filter by category
            search: Optional search term (case-insensitive partial match)
            page: Page number (default: 1)
            page_size: Items per page (default: 20, max: 100)
            include_deleted: Include soft-deleted products
        
        Returns:
            Dictionary with 'data' (products list) and 'pagination' metadata
        
        Raises:
            HTTPException: 404 if category not found
        """
        result = await self._service.list_products(
            category_id=category_id,
            search=search,
            page=page,
            page_size=page_size,
            include_deleted=include_deleted,
        )
        
        # Convert products to response DTOs
        products_data = [
            ProductResponse.from_entity(product)
            for product in result["data"]
        ]
        
        return {
            "data": products_data,
            "pagination": result["pagination"],
        }
    
    async def update_product(
        self,
        product_id: UUID,
        request: ProductUpdateRequest,
    ) -> ProductResponse:
        """
        Update a product.
        
        PUT /api/v1/products/{id}
        
        Args:
            product_id: Product UUID
            request: Product update request
        
        Returns:
            Updated product response
        
        Raises:
            HTTPException: 404 if not found, 409 if duplicate name
        """
        product = await self._service.update_product(
            id=product_id,
            name=request.name,
            category_id=request.category_id,
            description=request.description,
        )
        return ProductResponse.from_entity(product)
    
    async def delete_product(
        self,
        product_id: UUID,
    ) -> Response:
        """
        Delete a product (soft delete).
        
        DELETE /api/v1/products/{id}
        
        Args:
            product_id: Product UUID
        
        Returns:
            204 No Content response
        
        Raises:
            HTTPException: 404 if not found
        """
        await self._service.delete_product(id=product_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

