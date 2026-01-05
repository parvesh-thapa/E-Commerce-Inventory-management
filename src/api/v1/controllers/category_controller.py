"""
Category controller.

Handles HTTP requests for category endpoints.
Coordinates between API layer and service layer.
"""

from typing import List
from uuid import UUID

from fastapi import status
from fastapi.responses import Response

from src.application.services.category_service import CategoryService
from src.api.v1.schemas.category import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
)


class CategoryController:
    """
    Controller for category endpoints.
    
    Responsibilities:
    - Handle HTTP requests
    - Validate request data (via Pydantic)
    - Call service layer
    - Format responses
    - Handle HTTP status codes
    """
    
    def __init__(self, category_service: CategoryService):
        """
        Initialize controller.
        
        Args:
            category_service: Category service instance
        """
        self._service = category_service
    
    async def create_category(
        self,
        request: CategoryCreateRequest,
    ) -> CategoryResponse:
        """
        Create a new category.
        
        POST /api/v1/categories
        
        Args:
            request: Category creation request
        
        Returns:
            Created category response
        
        Raises:
            HTTPException: 409 if duplicate name, 400 if validation fails
        """
        category = await self._service.create_category(
            name=request.name,
            description=request.description,
        )
        return CategoryResponse.from_entity(category)
    
    async def get_category(
        self,
        category_id: UUID,
        include_deleted: bool = False,
    ) -> CategoryResponse:
        """
        Get category by ID.
        
        GET /api/v1/categories/{id}
        
        Args:
            category_id: Category UUID
            include_deleted: Include soft-deleted categories
        
        Returns:
            Category response
        
        Raises:
            HTTPException: 404 if not found
        """
        category = await self._service.get_category_by_id(
            id=category_id,
            include_deleted=include_deleted,
        )
        return CategoryResponse.from_entity(category)
    
    async def list_categories(
        self,
        include_deleted: bool = False,
    ) -> List[CategoryResponse]:
        """
        List all categories.
        
        GET /api/v1/categories
        
        Args:
            include_deleted: Include soft-deleted categories
        
        Returns:
            List of category responses
        """
        categories = await self._service.list_categories(
            include_deleted=include_deleted,
        )
        return [CategoryResponse.from_entity(cat) for cat in categories]
    
    async def update_category(
        self,
        category_id: UUID,
        request: CategoryUpdateRequest,
    ) -> CategoryResponse:
        """
        Update a category.
        
        PUT /api/v1/categories/{id}
        
        Args:
            category_id: Category UUID
            request: Category update request
        
        Returns:
            Updated category response
        
        Raises:
            HTTPException: 404 if not found, 409 if duplicate name
        """
        category = await self._service.update_category(
            id=category_id,
            name=request.name,
            description=request.description,
        )
        return CategoryResponse.from_entity(category)
    
    async def delete_category(
        self,
        category_id: UUID,
    ) -> Response:
        """
        Delete a category (soft delete).
        
        DELETE /api/v1/categories/{id}
        
        Args:
            category_id: Category UUID
        
        Returns:
            204 No Content response
        
        Raises:
            HTTPException: 404 if not found
        """
        await self._service.delete_category(id=category_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

