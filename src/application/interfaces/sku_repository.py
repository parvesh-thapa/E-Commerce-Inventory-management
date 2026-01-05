"""
SKU repository interface.

This defines the contract for SKU data access.
Implementations are in the infrastructure layer.

This follows the Dependency Inversion Principle:
- Application layer defines the interface (port)
- Infrastructure layer implements it (adapter)
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from src.domain.entities.sku import SKU


class SKURepository(ABC):
    """
    Repository interface for SKU entities.
    
    This interface defines all data access operations for SKUs.
    Implementations handle the actual database queries.
    """
    
    @abstractmethod
    async def create(self, sku: SKU) -> SKU:
        """
        Create a new SKU.
        
        Args:
            sku: SKU entity to create
        
        Returns:
            Created SKU (may have generated fields like ID)
        
        Raises:
            DuplicateSKUCodeException: If SKU code already exists
        """
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    async def delete(self, sku: SKU) -> None:
        """
        Soft delete a SKU.
        
        Sets deleted_at timestamp but doesn't remove from database.
        
        Args:
            sku: SKU to delete
        
        Raises:
            SKUNotFoundException: If SKU doesn't exist
        """
        pass
    
    @abstractmethod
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
                       (useful when updating to exclude current SKU)
        
        Returns:
            True if SKU with code exists, False otherwise
        """
        pass

