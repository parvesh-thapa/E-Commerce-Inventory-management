"""
Category repository interface.

This defines the contract for category data access.
Implementations are in the infrastructure layer.

This follows the Dependency Inversion Principle:
- Application layer defines the interface (port)
- Infrastructure layer implements it (adapter)
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from src.domain.entities.category import Category


class CategoryRepository(ABC):
    """
    Repository interface for Category entities.
    
    This interface defines all data access operations for categories.
    Implementations handle the actual database queries.
    """
    
    @abstractmethod
    async def create(self, category: Category) -> Category:
        """
        Create a new category.
        
        Args:
            category: Category entity to create
        
        Returns:
            Created category (may have generated fields like ID)
        
        Raises:
            DuplicateCategoryNameException: If name already exists
        """
        pass
    
    @abstractmethod
    async def find_by_id(self, id: UUID, include_deleted: bool = False) -> Optional[Category]:
        """
        Find category by ID.
        
        Args:
            id: Category UUID
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            Category if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def find_by_name(self, name: str, include_deleted: bool = False) -> Optional[Category]:
        """
        Find category by name.
        
        Args:
            name: Category name (exact match, case-sensitive)
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            Category if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def find_all(self, include_deleted: bool = False) -> List[Category]:
        """
        Find all categories.
        
        Args:
            include_deleted: If True, include soft-deleted categories
        
        Returns:
            List of all categories
        """
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    async def delete(self, category: Category) -> None:
        """
        Soft delete a category.
        
        Sets deleted_at timestamp but doesn't remove from database.
        
        Args:
            category: Category to delete
        
        Raises:
            CategoryNotFoundException: If category doesn't exist
        """
        pass
    
    @abstractmethod
    async def exists_by_name(self, name: str, exclude_id: Optional[UUID] = None) -> bool:
        """
        Check if a category with the given name exists.
        
        Args:
            name: Category name to check
            exclude_id: Optional category ID to exclude from check
                       (useful when updating to exclude current category)
        
        Returns:
            True if category with name exists, False otherwise
        """
        pass

