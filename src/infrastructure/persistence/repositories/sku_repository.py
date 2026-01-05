"""
SKU repository implementation.

Implements the SKURepository interface using SQLAlchemy.
This is the adapter that connects the application layer to the database.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.sku_repository import SKURepository
from src.domain.entities.sku import SKU
from src.domain.exceptions import (
    DuplicateSKUCodeException,
    SKUNotFoundException,
)
from src.infrastructure.persistence.mappers.sku_mapper import SKUMapper
from src.infrastructure.persistence.models.sku_model import SKUModel


class SKURepositoryImpl(SKURepository):
    """
    SQLAlchemy implementation of SKURepository.
    
    Handles all database operations for SKUs.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            session: SQLAlchemy async session
        """
        self._session = session
        self._mapper = SKUMapper()
    
    async def create(self, sku: SKU) -> SKU:
        """
        Create a new SKU.
        
        Args:
            sku: SKU entity to create
        
        Returns:
            Created SKU
        
        Raises:
            DuplicateSKUCodeException: If SKU code already exists
        """
        # Check for duplicate SKU code
        existing = await self.find_by_code(sku.sku_code, include_deleted=False)
        if existing:
            raise DuplicateSKUCodeException(sku.sku_code)
        
        # Convert to model
        model = self._mapper.to_model(sku)
        
        # Add to session
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        
        # Convert back to entity
        return self._mapper.to_entity(model)
    
    async def find_by_id(
        self,
        id: UUID,
        include_deleted: bool = False,
    ) -> Optional[SKU]:
        """
        Find SKU by ID.
        
        Args:
            id: SKU UUID
            include_deleted: If True, include soft-deleted SKUs
        
        Returns:
            SKU if found, None otherwise
        """
        query = select(SKUModel).where(SKUModel.id == id)
        
        if not include_deleted:
            query = query.where(SKUModel.deleted_at.is_(None))
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            return None
        
        return self._mapper.to_entity(model)
    
    async def find_by_code(
        self,
        sku_code: str,
        include_deleted: bool = False,
    ) -> Optional[SKU]:
        """
        Find SKU by code.
        
        Args:
            sku_code: SKU code (exact match, case-sensitive)
            include_deleted: If True, include soft-deleted SKUs
        
        Returns:
            SKU if found, None otherwise
        """
        query = select(SKUModel).where(SKUModel.sku_code == sku_code)
        
        if not include_deleted:
            query = query.where(SKUModel.deleted_at.is_(None))
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            return None
        
        return self._mapper.to_entity(model)
    
    async def find_by_product(
        self,
        product_id: UUID,
        include_deleted: bool = False,
    ) -> List[SKU]:
        """
        Find all SKUs for a product.
        
        Args:
            product_id: Product UUID
            include_deleted: If True, include soft-deleted SKUs
        
        Returns:
            List of SKUs for the product
        """
        query = select(SKUModel).where(SKUModel.product_id == product_id)
        
        if not include_deleted:
            query = query.where(SKUModel.deleted_at.is_(None))
        
        query = query.order_by(SKUModel.sku_code.asc())
        
        result = await self._session.execute(query)
        models = result.scalars().all()
        
        return [self._mapper.to_entity(model) for model in models]
    
    async def update(self, sku: SKU) -> SKU:
        """
        Update an existing SKU.
        
        Args:
            sku: SKU entity with updated values
        
        Returns:
            Updated SKU
        
        Raises:
            SKUNotFoundException: If SKU doesn't exist
            DuplicateSKUCodeException: If new code already exists
        """
        # Get existing model
        query = select(SKUModel).where(SKUModel.id == sku.id)
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            raise SKUNotFoundException(sku.id)
        
        # Check for duplicate code (excluding current SKU)
        if sku.sku_code != model.sku_code:
            existing = await self.find_by_code(sku.sku_code, include_deleted=False)
            if existing and existing.id != sku.id:
                raise DuplicateSKUCodeException(sku.sku_code)
        
        # Update model
        model.sku_code = sku.sku_code
        model.price = sku.price
        model.stock_quantity = sku.stock_quantity
        model.reorder_level = sku.reorder_level
        model.size = sku.size
        model.color = sku.color
        model.updated_at = sku.updated_at
        model.deleted_at = sku.deleted_at
        
        await self._session.flush()
        await self._session.refresh(model)
        
        return self._mapper.to_entity(model)
    
    async def delete(self, sku: SKU) -> None:
        """
        Soft delete a SKU.
        
        Args:
            sku: SKU to delete
        
        Raises:
            SKUNotFoundException: If SKU doesn't exist
        """
        # Get existing model
        query = select(SKUModel).where(SKUModel.id == sku.id)
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            raise SKUNotFoundException(sku.id)
        
        # Update deleted_at
        model.deleted_at = sku.deleted_at
        model.updated_at = sku.updated_at
        
        await self._session.flush()
    
    async def exists_by_code(
        self,
        sku_code: str,
        exclude_id: Optional[UUID] = None,
    ) -> bool:
        """
        Check if a SKU with the given code exists.
        
        Args:
            sku_code: SKU code to check
            exclude_id: Optional SKU ID to exclude from check
        
        Returns:
            True if SKU with code exists, False otherwise
        """
        query = select(SKUModel).where(
            SKUModel.sku_code == sku_code,
            SKUModel.deleted_at.is_(None),
        )
        
        if exclude_id:
            query = query.where(SKUModel.id != exclude_id)
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        return model is not None

