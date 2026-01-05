"""
Category routes.

Defines HTTP endpoints for category operations.
"""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Query, Depends

from src.api.v1.controllers.category_controller import CategoryController
from src.api.v1.schemas.category import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
)
from src.api.dependencies import get_category_controller

router = APIRouter(
    prefix="/categories",
    tags=["categories"],
)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=201,
    summary="Create category",
    description="Create a new product category",
)
async def create_category(
    request: CategoryCreateRequest,
    controller: CategoryController = Depends(get_category_controller),
) -> CategoryResponse:
    """
    Create a new category.
    
    - **name**: Category name (required, unique, 1-255 characters)
    - **description**: Optional description (max 1000 characters)
    """
    return await controller.create_category(request)


@router.get(
    "",
    response_model=List[CategoryResponse],
    summary="List categories",
    description="Get all categories",
)
async def list_categories(
    include_deleted: bool = Query(
        False,
        description="Include soft-deleted categories",
    ),
    controller: CategoryController = Depends(get_category_controller),
) -> List[CategoryResponse]:
    """
    List all categories.
    
    Returns all active categories by default.
    Set include_deleted=true to include soft-deleted categories.
    """
    return await controller.list_categories(include_deleted=include_deleted)


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Get category",
    description="Get category by ID",
)
async def get_category(
    category_id: UUID,
    include_deleted: bool = Query(
        False,
        description="Include soft-deleted categories",
    ),
    controller: CategoryController = Depends(get_category_controller),
) -> CategoryResponse:
    """
    Get a category by ID.
    
    - **category_id**: Category UUID
    """
    return await controller.get_category(category_id, include_deleted=include_deleted)


@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Update category",
    description="Update an existing category",
)
async def update_category(
    category_id: UUID,
    request: CategoryUpdateRequest,
    controller: CategoryController = Depends(get_category_controller),
) -> CategoryResponse:
    """
    Update a category.
    
    - **category_id**: Category UUID
    - **name**: New category name (required, unique, 1-255 characters)
    - **description**: New description (optional, max 1000 characters)
    """
    return await controller.update_category(category_id, request)


@router.delete(
    "/{category_id}",
    status_code=204,
    summary="Delete category",
    description="Soft delete a category",
)
async def delete_category(
    category_id: UUID,
    controller: CategoryController = Depends(get_category_controller),
):
    """
    Delete a category (soft delete).
    
    - **category_id**: Category UUID
    
    Note: Category cannot be deleted if it has products.
    """
    return await controller.delete_category(category_id)

