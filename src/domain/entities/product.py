"""
Product domain entity.

This is a pure domain entity with no dependencies on infrastructure.
It contains business logic and validation rules.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


class Product:
    """
    Product domain entity.
    
    Represents a product in the inventory system.
    Products belong to categories and can have multiple SKUs.
    
    Business Rules:
    - Name is required and must be unique within a category
    - Description is optional
    - Must belong to a category (category_id required)
    - Cannot be deleted if it has SKUs (enforced at service layer)
    - Soft delete is supported (deleted_at timestamp)
    """
    
    def __init__(
        self,
        id: UUID,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        deleted_at: Optional[datetime] = None,
    ):
        """
        Initialize a Product entity.
        
        Args:
            id: Unique identifier (UUID)
            name: Product name (required, unique within category)
            category_id: Category UUID (required)
            description: Optional description
            created_at: Creation timestamp
            updated_at: Last update timestamp
            deleted_at: Deletion timestamp (soft delete)
        """
        self.id = id
        self.name = name
        self.category_id = category_id
        self.description = description
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.deleted_at = deleted_at
    
    @classmethod
    def create(
        cls,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
    ) -> "Product":
        """
        Factory method to create a new Product.
        
        This method validates business rules and creates a new
        product with a generated UUID and timestamps.
        
        Args:
            name: Product name (will be validated)
            category_id: Category UUID (required)
            description: Optional description
        
        Returns:
            New Product instance
        
        Raises:
            ValueError: If name or category_id is invalid
        """
        # Validate name
        name = name.strip() if name else ""
        if not name:
            raise ValueError("Product name cannot be empty")
        if len(name) > 255:
            raise ValueError("Product name cannot exceed 255 characters")
        
        # Validate category_id
        if not category_id:
            raise ValueError("Product must belong to a category")
        
        # Validate description
        if description is not None:
            description = description.strip() if description else None
            if description and len(description) > 2000:
                raise ValueError("Product description cannot exceed 2000 characters")
        
        return cls(
            id=uuid4(),
            name=name,
            category_id=category_id,
            description=description,
        )
    
    def update(
        self,
        name: str,
        category_id: UUID,
        description: Optional[str] = None,
    ) -> None:
        """
        Update product name, category, and description.
        
        This method validates the new values and updates
        the product, setting updated_at timestamp.
        
        Args:
            name: New product name
            category_id: New category UUID
            description: New description (can be None to clear)
        
        Raises:
            ValueError: If name or category_id is invalid
        """
        # Validate name
        name = name.strip() if name else ""
        if not name:
            raise ValueError("Product name cannot be empty")
        if len(name) > 255:
            raise ValueError("Product name cannot exceed 255 characters")
        
        # Validate category_id
        if not category_id:
            raise ValueError("Product must belong to a category")
        
        # Validate description
        if description is not None:
            description = description.strip() if description else None
            if description and len(description) > 2000:
                raise ValueError("Product description cannot exceed 2000 characters")
        
        self.name = name
        self.category_id = category_id
        self.description = description
        self.updated_at = datetime.utcnow()
    
    def soft_delete(self) -> None:
        """
        Mark product as deleted (soft delete).
        
        Sets deleted_at timestamp to current time.
        Does not actually remove the product from the system.
        """
        if not self.deleted_at:
            self.deleted_at = datetime.utcnow()
            self.updated_at = datetime.utcnow()
    
    def restore(self) -> None:
        """
        Restore a soft-deleted product.
        
        Clears the deleted_at timestamp.
        """
        if self.deleted_at:
            self.deleted_at = None
            self.updated_at = datetime.utcnow()
    
    def is_deleted(self) -> bool:
        """Check if product is soft-deleted."""
        return self.deleted_at is not None
    
    def __eq__(self, other) -> bool:
        """Two products are equal if they have the same ID."""
        if not isinstance(other, Product):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"Product(id={self.id}, name='{self.name}', category_id={self.category_id})"

