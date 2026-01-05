"""
Product mapper.

Converts between domain entities and ORM models.
This maintains separation between domain and infrastructure layers.
"""

from src.domain.entities.product import Product
from src.infrastructure.persistence.models.product_model import ProductModel


class ProductMapper:
    """
    Mapper for Product entity <-> ProductModel.
    
    Handles conversion between domain entities and database models.
    """
    
    @staticmethod
    def to_model(product: Product) -> ProductModel:
        """
        Convert domain entity to ORM model.
        
        Args:
            product: Product domain entity
        
        Returns:
            ProductModel for database persistence
        """
        return ProductModel(
            id=product.id,
            name=product.name,
            description=product.description,
            category_id=product.category_id,
            created_at=product.created_at,
            updated_at=product.updated_at,
            deleted_at=product.deleted_at,
        )
    
    @staticmethod
    def to_entity(model: ProductModel) -> Product:
        """
        Convert ORM model to domain entity.
        
        Args:
            model: ProductModel from database
        
        Returns:
            Product domain entity
        """
        return Product(
            id=model.id,
            name=model.name,
            description=model.description,
            category_id=model.category_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

