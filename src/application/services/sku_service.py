"""
SKU service - Business logic for SKU operations.

This service contains the business logic and orchestrates
SKU operations. It uses repository interfaces to access data,
keeping the domain layer independent of infrastructure.
"""

from typing import List
from uuid import UUID
from decimal import Decimal

from src.application.interfaces.product_repository import ProductRepository
from src.application.interfaces.sku_repository import SKURepository
from src.domain.entities.sku import SKU
from src.domain.exceptions import (
    ProductNotFoundException,
    SKUNotFoundException,
    DuplicateSKUCodeException,
)


class SKUService:
    """
    Service for SKU business logic.
    
    Responsibilities:
    - Create SKUs with product validation
    - Update SKUs with duplicate code checking
    - Delete SKUs (soft delete)
    - List SKUs for a product
    - Handle business rule violations
    """
    
    def __init__(
        self,
        sku_repository: SKURepository,
        product_repository: ProductRepository,
    ):
        """
        Initialize SKU service.
        
        Args:
            sku_repository: Repository for SKU data access
            product_repository: Repository for product validation
        """
        self._sku_repo = sku_repository
        self._product_repo = product_repository
    
    async def create_sku(
        self,
        sku_code: str,
        product_id: UUID,
        price: Decimal,
        stock_quantity: int = 0,
        reorder_level: int = 0,
        size: str = None,
        color: str = None,
    ) -> SKU:
        """
        Create a new SKU.
        
        Business Rules:
        - SKU code must be globally unique
        - SKU code cannot be empty
        - SKU code max length: 100 characters
        - Product must exist
        - Price must be > 0
        - Price max 2 decimal places
        - Stock quantity must be >= 0
        - Reorder level must be >= 0
        - Size max length: 50 characters
        - Color max length: 50 characters
        
        Args:
            sku_code: SKU code (globally unique)
            product_id: Product UUID (required, product must exist)
            price: Price (must be > 0)
            stock_quantity: Current stock (default: 0, must be >= 0)
            reorder_level: Reorder threshold (default: 0, must be >= 0)
            size: Optional size variant
            color: Optional color variant
        
        Returns:
            Created SKU
        
        Raises:
            ValueError: If validation fails (from entity)
            ProductNotFoundException: If product doesn't exist
            DuplicateSKUCodeException: If SKU code already exists
        """
        # Validate product exists
        product = await self._product_repo.find_by_id(
            product_id,
            include_deleted=False,
        )
        if not product:
            raise ProductNotFoundException(product_id)
        
        # Check for duplicate SKU code
        existing = await self._sku_repo.find_by_code(
            sku_code,
            include_deleted=False,
        )
        if existing:
            raise DuplicateSKUCodeException(sku_code)
        
        # Create SKU entity (validates all fields)
        sku = SKU.create(
            sku_code=sku_code,
            product_id=product_id,
            price=price,
            stock_quantity=stock_quantity,
            reorder_level=reorder_level,
            size=size,
            color=color,
        )
        
        # Save to repository
        return await self._sku_repo.create(sku)
    
    async def get_sku_by_id(
        self,
        id: UUID,
        include_deleted: bool = False,
    ) -> SKU:
        """
        Get SKU by ID.
        
        Args:
            id: SKU UUID
            include_deleted: If True, include soft-deleted SKUs
        
        Returns:
            SKU entity
        
        Raises:
            SKUNotFoundException: If SKU not found
        """
        sku = await self._sku_repo.find_by_id(id, include_deleted=include_deleted)
        if not sku:
            raise SKUNotFoundException(id)
        return sku
    
    async def list_skus_by_product(
        self,
        product_id: UUID,
        include_deleted: bool = False,
    ) -> List[SKU]:
        """
        List all SKUs for a product.
        
        Args:
            product_id: Product UUID
            include_deleted: If True, include soft-deleted SKUs
        
        Returns:
            List of SKUs for the product
        
        Raises:
            ProductNotFoundException: If product doesn't exist
        """
        # Validate product exists
        product = await self._product_repo.find_by_id(
            product_id,
            include_deleted=False,
        )
        if not product:
            raise ProductNotFoundException(product_id)
        
        return await self._sku_repo.find_by_product(
            product_id,
            include_deleted=include_deleted,
        )
    
    async def update_sku(
        self,
        id: UUID,
        sku_code: str,
        price: Decimal,
        stock_quantity: int,
        reorder_level: int,
        size: str = None,
        color: str = None,
    ) -> SKU:
        """
        Update an existing SKU.
        
        Business Rules:
        - SKU must exist
        - New SKU code must be globally unique (excluding current SKU)
        - SKU code cannot be empty
        - Price must be > 0
        - Stock quantity must be >= 0
        - Reorder level must be >= 0
        
        Args:
            id: SKU UUID
            sku_code: New SKU code
            price: New price
            stock_quantity: New stock quantity
            reorder_level: New reorder level
            size: New size variant (can be None)
            color: New color variant (can be None)
        
        Returns:
            Updated SKU
        
        Raises:
            SKUNotFoundException: If SKU not found
            DuplicateSKUCodeException: If new code already exists
            ValueError: If validation fails (from entity)
        """
        # Get existing SKU
        sku = await self.get_sku_by_id(id, include_deleted=False)
        
        # Check if SKU code is being changed
        if sku.sku_code != sku_code:
            # Check for duplicate code (excluding current SKU)
            if await self._sku_repo.exists_by_code(sku_code, exclude_id=id):
                raise DuplicateSKUCodeException(sku_code)
        
        # Update SKU (validates all fields)
        sku.update(
            sku_code=sku_code,
            price=price,
            stock_quantity=stock_quantity,
            reorder_level=reorder_level,
            size=size,
            color=color,
        )
        
        # Save to repository
        return await self._sku_repo.update(sku)
    
    async def update_sku_stock(
        self,
        id: UUID,
        stock_quantity: int,
    ) -> SKU:
        """
        Update only the stock quantity of a SKU.
        
        This is a convenience method for frequent stock updates.
        
        Args:
            id: SKU UUID
            stock_quantity: New stock quantity (must be >= 0)
        
        Returns:
            Updated SKU
        
        Raises:
            SKUNotFoundException: If SKU not found
            ValueError: If stock_quantity is negative
        """
        # Get existing SKU
        sku = await self.get_sku_by_id(id, include_deleted=False)
        
        # Update stock (validates stock_quantity)
        sku.update_stock(stock_quantity)
        
        # Save to repository
        return await self._sku_repo.update(sku)
    
    async def delete_sku(self, id: UUID) -> None:
        """
        Soft delete a SKU.
        
        Business Rules:
        - SKU must exist
        
        Args:
            id: SKU UUID
        
        Raises:
            SKUNotFoundException: If SKU not found
        """
        # Get SKU
        sku = await self.get_sku_by_id(id, include_deleted=False)
        
        # Soft delete
        sku.soft_delete()
        
        # Save to repository
        await self._sku_repo.delete(sku)

