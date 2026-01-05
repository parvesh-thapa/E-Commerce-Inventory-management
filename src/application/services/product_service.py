"""
Product service - Business logic for product operations.

This service contains the business logic and orchestrates
product operations. It uses repository interfaces to access data,
keeping the domain layer independent of infrastructure.
"""

from math import ceil
from typing import Dict, List, Optional
from uuid import UUID

from src.application.interfaces.category_repository import CategoryRepository
from src.application.interfaces.product_repository import ProductRepository
from src.domain.entities.product import Product
from src.domain.exceptions import (
    CategoryNotFoundException,
    DuplicateProductNameException,
    ProductNotFoundException,
)


class ProductService:
    """
    Service for product business logic.
    
    Responsibilities:
    - Create products with category validation
    - Update products with duplicate name checking
    - Delete products (soft delete)
    - List products with search, filter, and pagination
    - Handle business rule violations
    """
    
    def __init__(
        self,
        product_repository: ProductRepository,
        category_repository: CategoryRepository,
    ):
        """
        Initialize product service.
        
        Args:
            product_repository: Repository for product data access
            category_repository: Repository for category validation
        """
        self._product_repo = product_repository
        self._category_repo = category_repository
    
    async def create_product(
        self,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
    ) -> Product:
        """
        Create a new product.
        
        Business Rules:
        - Name must be unique within category
        - Name cannot be empty
        - Name max length: 255 characters
        - Description max length: 2000 characters
        - Category must exist
        
        Args:
            name: Product name
            category_id: Category UUID
            description: Optional description
        
        Returns:
            Created product
        
        Raises:
            ValueError: If name is invalid (from entity validation)
            CategoryNotFoundException: If category doesn't exist
            DuplicateProductNameException: If name already exists in category
        """
        # Validate category exists
        category = await self._category_repo.find_by_id(
            category_id,
            include_deleted=False,
        )
        if not category:
            raise CategoryNotFoundException(category_id)
        
        # Check for duplicate name in category
        existing = await self._product_repo.find_by_name_and_category(
            name=name,
            category_id=category_id,
            include_deleted=False,
        )
        if existing:
            raise DuplicateProductNameException(name, category_id)
        
        # Create product entity (validates name)
        product = Product.create(
            name=name,
            category_id=category_id,
            description=description,
        )
        
        # Save to repository
        return await self._product_repo.create(product)
    
    async def get_product_by_id(
        self,
        id: UUID,
        include_deleted: bool = False,
    ) -> Product:
        """
        Get product by ID.
        
        Args:
            id: Product UUID
            include_deleted: If True, include soft-deleted products
        
        Returns:
            Product entity
        
        Raises:
            ProductNotFoundException: If product not found
        """
        product = await self._product_repo.find_by_id(
            id,
            include_deleted=include_deleted,
        )
        if not product:
            raise ProductNotFoundException(id)
        return product
    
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
        
        Args:
            category_id: Optional filter by category
            search: Optional search term (case-insensitive partial match)
            page: Page number (default: 1)
            page_size: Items per page (default: 20, max: 100)
            include_deleted: If True, include soft-deleted products
        
        Returns:
            Dictionary with 'data' (products list) and 'pagination' metadata
        
        Raises:
            CategoryNotFoundException: If category_id provided but category doesn't exist
        """
        # Validate category if provided
        if category_id:
            category = await self._category_repo.find_by_id(
                category_id,
                include_deleted=False,
            )
            if not category:
                raise CategoryNotFoundException(category_id)
        
        # Validate pagination parameters
        page = max(1, page)
        page_size = max(1, min(100, page_size))
        
        # Get products and total count
        products, total_count = await self._product_repo.find_all(
            category_id=category_id,
            search=search,
            include_deleted=include_deleted,
            page=page,
            page_size=page_size,
        )
        
        # Calculate pagination metadata
        total_pages = ceil(total_count / page_size) if total_count > 0 else 0
        
        pagination = {
            "page": page,
            "page_size": page_size,
            "total_items": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_previous": page > 1,
        }
        
        return {
            "data": products,
            "pagination": pagination,
        }
    
    async def update_product(
        self,
        id: UUID,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
    ) -> Product:
        """
        Update an existing product.
        
        Business Rules:
        - Product must exist
        - Category must exist (if category_id changed)
        - New name must be unique within category (excluding current product)
        - Name cannot be empty
        - Name max length: 255 characters
        - Description max length: 2000 characters
        
        Args:
            id: Product UUID
            name: New product name
            category_id: New category UUID
            description: New description (can be None)
        
        Returns:
            Updated product
        
        Raises:
            ProductNotFoundException: If product not found
            CategoryNotFoundException: If category doesn't exist
            DuplicateProductNameException: If new name already exists in category
            ValueError: If name is invalid (from entity validation)
        """
        # Get existing product
        product = await self.get_product_by_id(id, include_deleted=False)
        
        # Validate category exists (if changed)
        if product.category_id != category_id:
            category = await self._category_repo.find_by_id(
                category_id,
                include_deleted=False,
            )
            if not category:
                raise CategoryNotFoundException(category_id)
        
        # Check if name is being changed
        if product.name != name or product.category_id != category_id:
            # Check for duplicate name in category (excluding current product)
            if await self._product_repo.exists_by_name_and_category(
                name=name,
                category_id=category_id,
                exclude_id=id,
            ):
                raise DuplicateProductNameException(name, category_id)
        
        # Update product (validates name)
        product.update(name=name, category_id=category_id, description=description)
        
        # Save to repository
        return await self._product_repo.update(product)
    
    async def delete_product(self, id: UUID) -> None:
        """
        Soft delete a product.
        
        Business Rules:
        - Product must exist
        - Note: Cannot delete if has SKUs (will be checked when SKU module is added)
        
        Args:
            id: Product UUID
        
        Raises:
            ProductNotFoundException: If product not found
        """
        # Get product
        product = await self.get_product_by_id(id, include_deleted=False)
        
        # Soft delete
        product.soft_delete()
        
        # Save to repository
        await self._product_repo.delete(product)

