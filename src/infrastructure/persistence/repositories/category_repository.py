"""
Category repository implementation.

Implements the CategoryRepository interface using SQLAlchemy.
This is the adapter that connects the application layer to the database.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.application.interfaces.category_repository import CategoryRepository
from src.domain.entities.category import Category
from src.domain.exceptions import DuplicateCategoryNameException
from src.infrastructure.persistence.mappers.category_mapper import CategoryMapper
from src.infrastructure.persistence.models.category_model import CategoryModel


class CategoryRepositoryImpl(CategoryRepository):
    """
    SQLAlchemy implementation of CategoryRepository.
    
    Handles all database operations for categories.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            session: SQLAlchemy async session
        """
        self._session = session
        self._mapper = CategoryMapper()
    
    async def create(self, category: Category) -> Category:
        """
        Create a new category.
        
        Args:
            category: Category entity to create
        
        Returns:
            Created category
        
        Raises:
            DuplicateCategoryNameException: If name already exists
        """
        # Check for duplicate name
        existing = await self.find_by_name(category.name, include_deleted=False)
        if existing:
            raise DuplicateCategoryNameException(category.name)
        
        # Convert to model
        model = self._mapper.to_model(category)
        
        # Add to session
        self._session.add(model)
        await self._session.flush()  # Flush to get any DB-generated values
        await self._session.refresh(model)  # Refresh to get updated timestamps
        
        # Convert back to entity
        return self._mapper.to_entity(model)
    
    async def find_by_id(
        self,
        id: UUID,
        include_deleted: bool = False,
    ) -> Optional[Category]:
        """
        Find category by ID.
        
        Args:
            id: Category UUID
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            Category if found, None otherwise
        """
        query = select(CategoryModel).where(CategoryModel.id == id)
        
        if not include_deleted:
            query = query.where(CategoryModel.deleted_at.is_(None))
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            return None
        
        return self._mapper.to_entity(model)
    
    async def find_by_name(
        self,
        name: str,
        include_deleted: bool = False,
    ) -> Optional[Category]:
        """
        Find category by name.
        
        Args:
            name: Category name (exact match, case-sensitive)
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            Category if found, None otherwise
        """
        query = select(CategoryModel).where(CategoryModel.name == name)
        
        if not include_deleted:
            query = query.where(CategoryModel.deleted_at.is_(None))
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            return None
        
        return self._mapper.to_entity(model)
    
    async def find_all(self, include_deleted: bool = False) -> List[Category]:
        """
        Find all categories.
        
        Args:
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            List of all categories
        """
        query = select(CategoryModel)
        
        if not include_deleted:
            query = query.where(CategoryModel.deleted_at.is_(None))
        
        query = query.order_by(CategoryModel.name.asc())
        
        result = await self._session.execute(query)
        models = result.scalars().all()
        
        return [self._mapper.to_entity(model) for model in models]
    
    async def update(self, category: Category) -> Category:
        """
        Update an existing category.
        
        Args:
            category: Category entity with updated values
        
        Returns:
            Updated category
        
        Raises:
            CategoryNotFoundException: If category doesn't exist
            DuplicateCategoryNameException: If new name already exists
        """
        # Get existing model
        query = select(CategoryModel).where(CategoryModel.id == category.id)
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            from src.domain.exceptions import CategoryNotFoundException
            raise CategoryNotFoundException(category.id)
        
        # Check for duplicate name (excluding current category)
        if category.name != model.name:
            existing = await self.find_by_name(category.name, include_deleted=False)
            if existing and existing.id != category.id:
                raise DuplicateCategoryNameException(category.name)
        
        # Update model
        model.name = category.name
        model.description = category.description
        model.updated_at = category.updated_at
        model.deleted_at = category.deleted_at
        
        await self._session.flush()
        await self._session.refresh(model)
        
        return self._mapper.to_entity(model)
    
    async def delete(self, category: Category) -> None:
        """
        Soft delete a category.
        
        Args:
            category: Category to delete
        
        Raises:
            CategoryNotFoundException: If category doesn't exist
        """
        # Get existing model
        query = select(CategoryModel).where(CategoryModel.id == category.id)
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            from src.domain.exceptions import CategoryNotFoundException
            raise CategoryNotFoundException(category.id)
        
        # Update deleted_at
        model.deleted_at = category.deleted_at
        model.updated_at = category.updated_at
        
        await self._session.flush()
    
    async def exists_by_name(
        self,
        name: str,
        exclude_id: Optional[UUID] = None,
    ) -> bool:
        """
        Check if a category with the given name exists.
        
        Args:
            name: Category name to check
            exclude_id: Optional category ID to exclude from check
        
        Returns:
            True if category with name exists, False otherwise
        """
        query = select(CategoryModel).where(
            CategoryModel.name == name,
            CategoryModel.deleted_at.is_(None),
        )
        
        if exclude_id:
            query = query.where(CategoryModel.id != exclude_id)
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        return model is not None

