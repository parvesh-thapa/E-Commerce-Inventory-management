"""
SKU mapper.

Converts between domain entities and ORM models.
This maintains separation between domain and infrastructure layers.
"""

from src.domain.entities.sku import SKU
from src.infrastructure.persistence.models.sku_model import SKUModel


class SKUMapper:
    """
    Mapper for SKU entity <-> SKUModel.
    
    Handles conversion between domain entities and database models.
    """
    
    @staticmethod
    def to_model(sku: SKU) -> SKUModel:
        """
        Convert domain entity to ORM model.
        
        Args:
            sku: SKU domain entity
        
        Returns:
            SKUModel for database persistence
        """
        return SKUModel(
            id=sku.id,
            sku_code=sku.sku_code,
            product_id=sku.product_id,
            size=sku.size,
            color=sku.color,
            price=sku.price,
            stock_quantity=sku.stock_quantity,
            reorder_level=sku.reorder_level,
            created_at=sku.created_at,
            updated_at=sku.updated_at,
            deleted_at=sku.deleted_at,
        )
    
    @staticmethod
    def to_entity(model: SKUModel) -> SKU:
        """
        Convert ORM model to domain entity.
        
        Args:
            model: SKUModel from database
        
        Returns:
            SKU domain entity
        """
        return SKU(
            id=model.id,
            sku_code=model.sku_code,
            product_id=model.product_id,
            price=model.price,
            stock_quantity=model.stock_quantity,
            reorder_level=model.reorder_level,
            size=model.size,
            color=model.color,
            created_at=model.created_at,
            updated_at=model.updated_at,
            deleted_at=model.deleted_at,
        )

