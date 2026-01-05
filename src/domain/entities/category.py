"""
Category domain entity.

This is a pure domain entity with no dependencies on infrastructure.
It contains business logic and validation rules.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


class Category:
    """
    Category domain entity.
    
    Represents a product category in the inventory system.
    Categories are used to organize products.
    
    Business Rules:
    - Name is required and must be unique globally
    - Description is optional
    - Cannot be deleted if it has products (enforced at service layer)
    - Soft delete is supported (deleted_at timestamp)
    """
    
    def __init__(
        self,
        id: UUID,
        name: str,
        description: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        deleted_at: Optional[datetime] = None,
    ):
        """
        Initialize a Category entity.
        
        Args:
            id: Unique identifier (UUID)
            name: Category name (required, must be unique)
            description: Optional description
            created_at: Creation timestamp
            updated_at: Last update timestamp
            deleted_at: Deletion timestamp (soft delete)
        """
        self.id = id
        self.name = name
        self.description = description
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.deleted_at = deleted_at
    
    @classmethod
    def create(
        cls,
        name: str,
        description: Optional[str] = None,
    ) -> "Category":
        """
        Factory method to create a new Category.
        
        This method validates business rules and creates a new
        category with a generated UUID and timestamps.
        
        Args:
            name: Category name (will be validated)
            description: Optional description
        
        Returns:
            New Category instance
        
        Raises:
            ValueError: If name is invalid
        """
        # Validate name
        name = name.strip() if name else ""
        if not name:
            raise ValueError("Category name cannot be empty")
        if len(name) > 255:
            raise ValueError("Category name cannot exceed 255 characters")
        
        # Validate description
        if description is not None:
            description = description.strip() if description else None
            if description and len(description) > 1000:
                raise ValueError("Category description cannot exceed 1000 characters")
        
        return cls(
            id=uuid4(),
            name=name,
            description=description,
        )
    
    def update(
        self,
        name: str,
        description: Optional[str] = None,
    ) -> None:
        """
        Update category name and description.
        
        This method validates the new values and updates
        the category, setting updated_at timestamp.
        
        Args:
            name: New category name
            description: New description (can be None to clear)
        
        Raises:
            ValueError: If name is invalid
        """
        # Validate name
        name = name.strip() if name else ""
        if not name:
            raise ValueError("Category name cannot be empty")
        if len(name) > 255:
            raise ValueError("Category name cannot exceed 255 characters")
        
        # Validate description
        if description is not None:
            description = description.strip() if description else None
            if description and len(description) > 1000:
                raise ValueError("Category description cannot exceed 1000 characters")
        
        self.name = name
        self.description = description
        self.updated_at = datetime.utcnow()
    
    def soft_delete(self) -> None:
        """
        Mark category as deleted (soft delete).
        
        Sets deleted_at timestamp to current time.
        Does not actually remove the category from the system.
        """
        if not self.deleted_at:
            self.deleted_at = datetime.utcnow()
            self.updated_at = datetime.utcnow()
    
    def restore(self) -> None:
        """
        Restore a soft-deleted category.
        
        Clears the deleted_at timestamp.
        """
        if self.deleted_at:
            self.deleted_at = None
            self.updated_at = datetime.utcnow()
    
    def is_deleted(self) -> bool:
        """Check if category is soft-deleted."""
        return self.deleted_at is not None
    
    def __eq__(self, other) -> bool:
        """Two categories are equal if they have the same ID."""
        if not isinstance(other, Category):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"Category(id={self.id}, name='{self.name}')"

