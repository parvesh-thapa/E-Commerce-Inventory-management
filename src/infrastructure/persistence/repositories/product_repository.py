"""
Product repository implementation.

Implements the ProductRepository interface using SQLAlchemy.
This is the adapter that connects the application layer to the database.
"""

from math import ceil
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.application.interfaces.product_repository import ProductRepository
from src.domain.entities.product import Product
from src.domain.exceptions import (
    DuplicateProductNameException,
    ProductNotFoundException,
)
from src.infrastructure.persistence.mappers.product_mapper import ProductMapper
from src.infrastructure.persistence.models.product_model import ProductModel


class ProductRepositoryImpl(ProductRepository):
    """
    SQLAlchemy implementation of ProductRepository.
    
    Handles all database operations for products, including
    search, filtering, and pagination.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            session: SQLAlchemy async session
        """
        self._session = session
        self._mapper = ProductMapper()
    
    async def create(self, product: Product) -> Product:
        """
        Create a new product.
        
        Args:
            product: Product entity to create
        
        Returns:
            Created product
        
        Raises:
            DuplicateProductNameException: If name already exists in category
        """
        # Check for duplicate name in category
        existing = await self.find_by_name_and_category(
            product.name,
            product.category_id,
            include_deleted=False,
        )
        if existing:
            raise DuplicateProductNameException(product.name, product.category_id)
        
        # Convert to model
        model = self._mapper.to_model(product)
        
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
    ) -> Optional[Product]:
        """
        Find product by ID.
        
        Args:
            id: Product UUID
            include_deleted: If True, include soft-deleted products
        
        Returns:
            Product if found, None otherwise
        """
        query = select(ProductModel).where(ProductModel.id == id)
        
        if not include_deleted:
            query = query.where(ProductModel.deleted_at.is_(None))
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            return None
        
        return self._mapper.to_entity(model)
    
    async def find_by_name_and_category(
        self,
        name: str,
        category_id: UUID,
        include_deleted: bool = False,
    ) -> Optional[Product]:
        """
        Find product by name and category.
        
        Args:
            name: Product name (exact match, case-sensitive)
            category_id: Category UUID
            include_deleted: If True, include soft-deleted products
        
        Returns:
            Product if found, None otherwise
        """
        query = select(ProductModel).where(
            and_(
                ProductModel.name == name,
                ProductModel.category_id == category_id,
            )
        )
        
        if not include_deleted:
            query = query.where(ProductModel.deleted_at.is_(None))
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            return None
        
        return self._mapper.to_entity(model)
    
    async def find_all(
        self,
        category_id: Optional[UUID] = None,
        search: Optional[str] = None,
        include_deleted: bool = False,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Product], int]:
        """
        Find all products with optional filtering, search, and pagination.
        
        Args:
            category_id: Optional filter by category
            search: Optional search term (case-insensitive partial match on name)
            include_deleted: If True, include soft-deleted products
            page: Page number (1-based)
            page_size: Items per page
        
        Returns:
            Tuple of (products list, total count)
        """
        # Build base query
        query = select(ProductModel)
        
        # Build filters
        filters = []
        
        # Soft delete filter
        if not include_deleted:
            filters.append(ProductModel.deleted_at.is_(None))
        
        # Category filter
        if category_id:
            filters.append(ProductModel.category_id == category_id)
        
        # Search filter (case-insensitive partial match)
        if search:
            search_term = search.strip()
            if search_term:
                # Sanitize: remove SQL wildcards (we add them)
                search_term = search_term.replace("%", "").replace("_", "")
                # Limit length
                if len(search_term) > 100:
                    search_term = search_term[:100]
                # Case-insensitive partial match
                filters.append(ProductModel.name.ilike(f"%{search_term}%"))
        
        # Apply filters
        if filters:
            query = query.where(and_(*filters))
        
        # Get total count (before pagination)
        count_query = select(func.count()).select_from(ProductModel)
        if filters:
            count_query = count_query.where(and_(*filters))
        
        count_result = await self._session.execute(count_query)
        total_count = count_result.scalar() or 0
        
        # Pagination
        page = max(1, page)
        page_size = max(1, min(100, page_size))
        offset = (page - 1) * page_size
        
        query = query.offset(offset).limit(page_size)
        
        # Ordering (consistent results)
        query = query.order_by(ProductModel.name.asc(), ProductModel.id.asc())
        
        # Execute query
        result = await self._session.execute(query)
        models = result.scalars().all()
        
        # Convert to entities
        products = [self._mapper.to_entity(model) for model in models]
        
        return products, total_count
    
    async def update(self, product: Product) -> Product:
        """
        Update an existing product.
        
        Args:
            product: Product entity with updated values
        
        Returns:
            Updated product
        
        Raises:
            ProductNotFoundException: If product doesn't exist
            DuplicateProductNameException: If new name already exists in category
        """
        # Get existing model
        query = select(ProductModel).where(ProductModel.id == product.id)
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            raise ProductNotFoundException(product.id)
        
        # Check for duplicate name in category (excluding current product)
        if product.name != model.name or product.category_id != model.category_id:
            existing = await self.find_by_name_and_category(
                product.name,
                product.category_id,
                include_deleted=False,
            )
            if existing and existing.id != product.id:
                raise DuplicateProductNameException(product.name, product.category_id)
        
        # Update model
        model.name = product.name
        model.description = product.description
        model.category_id = product.category_id
        model.updated_at = product.updated_at
        model.deleted_at = product.deleted_at
        
        await self._session.flush()
        await self._session.refresh(model)
        
        return self._mapper.to_entity(model)
    
    async def delete(self, product: Product) -> None:
        """
        Soft delete a product.
        
        Args:
            product: Product to delete
        
        Raises:
            ProductNotFoundException: If product doesn't exist
        """
        # Get existing model
        query = select(ProductModel).where(ProductModel.id == product.id)
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        if not model:
            raise ProductNotFoundException(product.id)
        
        # Update deleted_at
        model.deleted_at = product.deleted_at
        model.updated_at = product.updated_at
        
        await self._session.flush()
    
    async def exists_by_name_and_category(
        self,
        name: str,
        category_id: UUID,
        exclude_id: Optional[UUID] = None,
    ) -> bool:
        """
        Check if a product with the given name exists in the category.
        
        Args:
            name: Product name to check
            category_id: Category UUID
            exclude_id: Optional product ID to exclude from check
        
        Returns:
            True if product with name exists in category, False otherwise
        """
        query = select(ProductModel).where(
            and_(
                ProductModel.name == name,
                ProductModel.category_id == category_id,
                ProductModel.deleted_at.is_(None),
            )
        )
        
        if exclude_id:
            query = query.where(ProductModel.id != exclude_id)
        
        result = await self._session.execute(query)
        model = result.scalar_one_or_none()
        
        return model is not None

