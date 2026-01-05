"""
Product repository interface.

This defines the contract for product data access.
Implementations are in the infrastructure layer.

This follows the Dependency Inversion Principle:
- Application layer defines the interface (port)
- Infrastructure layer implements it (adapter)
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID

from src.domain.entities.product import Product


class ProductRepository(ABC):
    """
    Repository interface for Product entities.
    
    This interface defines all data access operations for products.
    Implementations handle the actual database queries.
    """
    
    @abstractmethod
    async def create(self, product: Product) -> Product:
        """
        Create a new product.
        
        Args:
            product: Product entity to create
        
        Returns:
            Created product (may have generated fields like ID)
        
        Raises:
            DuplicateProductNameException: If name already exists in category
        """
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    async def delete(self, product: Product) -> None:
        """
        Soft delete a product.
        
        Sets deleted_at timestamp but doesn't remove from database.
        
        Args:
            product: Product to delete
        
        Raises:
            ProductNotFoundException: If product doesn't exist
        """
        pass
    
    @abstractmethod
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
                       (useful when updating to exclude current product)
        
        Returns:
            True if product with name exists in category, False otherwise
        """
        pass

