"""
Category mapper.

Converts between domain entities and ORM models.
This maintains separation between domain and infrastructure layers.
"""

from src.domain.entities.category import Category
from src.infrastructure.persistence.models.category_model import CategoryModel


class CategoryMapper:
    """
    Mapper for Category entity <-> CategoryModel.
    
    Handles conversion between domain entities and database models.
    """
    
    @staticmethod
    def to_model(category: Category) -> CategoryModel:
        """
        Convert domain entity to ORM model.
        
        Args:
            category: Category domain entity
        
        Returns:
            CategoryModel for database persistence
        """
        return CategoryModel(
            id=category.id,
            name=category.name,
            description=category.description,
            created_at=category.created_at,
            updated_at=category.updated_at,
            deleted_at=category.deleted_at,
        )
    
    @staticmethod
    def to_entity(model: CategoryModel) -> Category:
        """
        Convert ORM model to domain entity.
        
        Args:
            model: CategoryModel from database
        
        Returns:
            Category domain entity
        """
        return Category(
            id=model.id,
            name=model.name,
            description=model.description,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

