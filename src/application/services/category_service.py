"""
Category service - Business logic for category operations.

This service contains the business logic and orchestrates
category operations. It uses the repository interface to
access data, keeping the domain layer independent of infrastructure.
"""

from typing import List, Optional
from uuid import UUID

from src.application.interfaces.category_repository import CategoryRepository
from src.domain.entities.category import Category
from src.domain.exceptions import (
    CategoryNotFoundException,
    DuplicateCategoryNameException,
)


class CategoryService:
    """
    Service for category business logic.
    
    Responsibilities:
    - Create categories with validation
    - Update categories with duplicate name checking
    - Delete categories (with business rule checks)
    - List categories
    - Handle business rule violations
    """
    
    def __init__(self, category_repository: CategoryRepository):
        """
        Initialize category service.
        
        Args:
            category_repository: Repository for category data access
        """
        self._repository = category_repository
    
    async def create_category(
        self,
        name: str,
        description: Optional[str] = None,
    ) -> Category:
        """
        Create a new category.
        
        Business Rules:
        - Name must be unique globally
        - Name cannot be empty
        - Name max length: 255 characters
        - Description max length: 1000 characters
        
        Args:
            name: Category name
            description: Optional description
        
        Returns:
            Created category
        
        Raises:
            ValueError: If name is invalid (from entity validation)
            DuplicateCategoryNameException: If name already exists
        """
        # Check for duplicate name
        existing = await self._repository.find_by_name(name, include_deleted=False)
        if existing:
            raise DuplicateCategoryNameException(name)
        
        # Create category entity (validates name)
        category = Category.create(name=name, description=description)
        
        # Save to repository
        return await self._repository.create(category)
    
    async def get_category_by_id(
        self,
        id: UUID,
        include_deleted: bool = False,
    ) -> Category:
        """
        Get category by ID.
        
        Args:
            id: Category UUID
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            Category entity
        
        Raises:
            CategoryNotFoundException: If category not found
        """
        category = await self._repository.find_by_id(id, include_deleted=include_deleted)
        if not category:
            raise CategoryNotFoundException(id)
        return category
    
    async def list_categories(
        self,
        include_deleted: bool = False,
    ) -> List[Category]:
        """
        List all categories.
        
        Args:
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            List of categories
        """
        return await self._repository.find_all(include_deleted=include_deleted)
    
    async def update_category(
        self,
        id: UUID,
        name: str,
        description: Optional[str] = None,
    ) -> Category:
        """
        Update an existing category.
        
        Business Rules:
        - Category must exist
        - New name must be unique (excluding current category)
        - Name cannot be empty
        - Name max length: 255 characters
        - Description max length: 1000 characters
        
        Args:
            id: Category UUID
            name: New category name
            description: New description (can be None)
        
        Returns:
            Updated category
        
        Raises:
            CategoryNotFoundException: If category not found
            DuplicateCategoryNameException: If new name already exists
            ValueError: If name is invalid (from entity validation)
        """
        # Get existing category
        category = await self.get_category_by_id(id, include_deleted=False)
        
        # Check if name is being changed
        if category.name != name:
            # Check for duplicate name (excluding current category)
            if await self._repository.exists_by_name(name, exclude_id=id):
                raise DuplicateCategoryNameException(name)
        
        # Update category (validates name)
        category.update(name=name, description=description)
        
        # Save to repository
        return await self._repository.update(category)
    
    async def delete_category(self, id: UUID) -> None:
        """
        Soft delete a category.
        
        Business Rules:
        - Category must exist
        - Category must not have products (checked at API layer or service layer)
          Note: For now, we'll check this at the service layer when we add products
        
        Args:
            id: Category UUID
        
        Raises:
            CategoryNotFoundException: If category not found
        """
        # Get category
        category = await self.get_category_by_id(id, include_deleted=False)
        
        # Soft delete
        category.soft_delete()
        
        # Save to repository
        await self._repository.delete(category)

