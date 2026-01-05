"""
SKU domain entity.

This is a pure domain entity with no dependencies on infrastructure.
It contains business logic and validation rules.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4


class SKU:
    """
    SKU (Stock Keeping Unit) domain entity.
    
    Represents a specific variant of a product (e.g., size, color).
    Each SKU has a unique code, price, and stock quantity.
    
    Business Rules:
    - SKU code is required and must be globally unique
    - Must belong to a product (product_id required)
    - Price must be > 0
    - Stock quantity must be >= 0
    - Reorder level must be >= 0
    - Size and color are optional variant attributes
    - Soft delete is supported (deleted_at timestamp)
    """
    
    def __init__(
        self,
        id: UUID,
        sku_code: str,
        product_id: UUID,
        price: Decimal,
        stock_quantity: int = 0,
        reorder_level: int = 0,
        size: Optional[str] = None,
        color: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        deleted_at: Optional[datetime] = None,
    ):
        """
        Initialize a SKU entity.
        
        Args:
            id: Unique identifier (UUID)
            sku_code: SKU code (required, globally unique)
            product_id: Product UUID (required)
            price: Price (required, must be > 0)
            stock_quantity: Current stock (default: 0, must be >= 0)
            reorder_level: Reorder threshold (default: 0, must be >= 0)
            size: Optional size variant
            color: Optional color variant
            created_at: Creation timestamp
            updated_at: Last update timestamp
            deleted_at: Deletion timestamp (soft delete)
        """
        self.id = id
        self.sku_code = sku_code
        self.product_id = product_id
        self.price = price
        self.stock_quantity = stock_quantity
        self.reorder_level = reorder_level
        self.size = size
        self.color = color
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.deleted_at = deleted_at
    
    @classmethod
    def create(
        cls,
        sku_code: str,
        product_id: UUID,
        price: Decimal,
        stock_quantity: int = 0,
        reorder_level: int = 0,
        size: Optional[str] = None,
        color: Optional[str] = None,
    ) -> "SKU":
        """
        Factory method to create a new SKU.
        
        This method validates business rules and creates a new
        SKU with a generated UUID and timestamps.
        
        Args:
            sku_code: SKU code (will be validated)
            product_id: Product UUID (required)
            price: Price (must be > 0)
            stock_quantity: Current stock (default: 0, must be >= 0)
            reorder_level: Reorder threshold (default: 0, must be >= 0)
            size: Optional size variant
            color: Optional color variant
        
        Returns:
            New SKU instance
        
        Raises:
            ValueError: If validation fails
        """
        # Validate SKU code
        sku_code = sku_code.strip() if sku_code else ""
        if not sku_code:
            raise ValueError("SKU code cannot be empty")
        if len(sku_code) > 100:
            raise ValueError("SKU code cannot exceed 100 characters")
        
        # Validate product_id
        if not product_id:
            raise ValueError("SKU must belong to a product")
        
        # Validate price
        if price <= 0:
            raise ValueError("Price must be greater than 0")
        # Check decimal places (max 2)
        if price.as_tuple().exponent < -2:
            raise ValueError("Price cannot have more than 2 decimal places")
        
        # Validate stock_quantity
        if stock_quantity < 0:
            raise ValueError("Stock quantity cannot be negative")
        
        # Validate reorder_level
        if reorder_level < 0:
            raise ValueError("Reorder level cannot be negative")
        
        # Validate size
        if size is not None:
            size = size.strip() if size else None
            if size and len(size) > 50:
                raise ValueError("Size cannot exceed 50 characters")
        
        # Validate color
        if color is not None:
            color = color.strip() if color else None
            if color and len(color) > 50:
                raise ValueError("Color cannot exceed 50 characters")
        
        return cls(
            id=uuid4(),
            sku_code=sku_code,
            product_id=product_id,
            price=price,
            stock_quantity=stock_quantity,
            reorder_level=reorder_level,
            size=size,
            color=color,
        )
    
    def update(
        self,
        sku_code: str,
        price: Decimal,
        stock_quantity: int,
        reorder_level: int,
        size: Optional[str] = None,
        color: Optional[str] = None,
    ) -> None:
        """
        Update SKU attributes.
        
        This method validates the new values and updates
        the SKU, setting updated_at timestamp.
        
        Args:
            sku_code: New SKU code
            price: New price (must be > 0)
            stock_quantity: New stock quantity (must be >= 0)
            reorder_level: New reorder level (must be >= 0)
            size: New size variant (can be None)
            color: New color variant (can be None)
        
        Raises:
            ValueError: If validation fails
        """
        # Validate SKU code
        sku_code = sku_code.strip() if sku_code else ""
        if not sku_code:
            raise ValueError("SKU code cannot be empty")
        if len(sku_code) > 100:
            raise ValueError("SKU code cannot exceed 100 characters")
        
        # Validate price
        if price <= 0:
            raise ValueError("Price must be greater than 0")
        if price.as_tuple().exponent < -2:
            raise ValueError("Price cannot have more than 2 decimal places")
        
        # Validate stock_quantity
        if stock_quantity < 0:
            raise ValueError("Stock quantity cannot be negative")
        
        # Validate reorder_level
        if reorder_level < 0:
            raise ValueError("Reorder level cannot be negative")
        
        # Validate size
        if size is not None:
            size = size.strip() if size else None
            if size and len(size) > 50:
                raise ValueError("Size cannot exceed 50 characters")
        
        # Validate color
        if color is not None:
            color = color.strip() if color else None
            if color and len(color) > 50:
                raise ValueError("Color cannot exceed 50 characters")
        
        self.sku_code = sku_code
        self.price = price
        self.stock_quantity = stock_quantity
        self.reorder_level = reorder_level
        self.size = size
        self.color = color
        self.updated_at = datetime.utcnow()
    
    def update_stock(self, stock_quantity: int) -> None:
        """
        Update only the stock quantity.
        
        This is a convenience method for frequent stock updates.
        
        Args:
            stock_quantity: New stock quantity (must be >= 0)
        
        Raises:
            ValueError: If stock_quantity is negative
        """
        if stock_quantity < 0:
            raise ValueError("Stock quantity cannot be negative")
        
        self.stock_quantity = stock_quantity
        self.updated_at = datetime.utcnow()
    
    def soft_delete(self) -> None:
        """
        Mark SKU as deleted (soft delete).
        
        Sets deleted_at timestamp to current time.
        Does not actually remove the SKU from the system.
        """
        if not self.deleted_at:
            self.deleted_at = datetime.utcnow()
            self.updated_at = datetime.utcnow()
    
    def restore(self) -> None:
        """
        Restore a soft-deleted SKU.
        
        Clears the deleted_at timestamp.
        """
        if self.deleted_at:
            self.deleted_at = None
            self.updated_at = datetime.utcnow()
    
    def is_deleted(self) -> bool:
        """Check if SKU is soft-deleted."""
        return self.deleted_at is not None
    
    def __eq__(self, other) -> bool:
        """Two SKUs are equal if they have the same ID."""
        if not isinstance(other, SKU):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"SKU(id={self.id}, sku_code='{self.sku_code}', product_id={self.product_id})"

