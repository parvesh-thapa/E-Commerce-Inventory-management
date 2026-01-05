"""
SKU ORM model.

SQLAlchemy model representing the skus table.
This is separate from the domain entity to maintain
separation between domain and infrastructure.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey, CheckConstraint

from src.infrastructure.database.base import Base
from src.infrastructure.database.types import UUIDType


class SKUModel(Base):
    """
    SKU database model.
    
    Maps to the 'skus' table in PostgreSQL.
    """
    
    __tablename__ = "skus"
    
    # Columns
    id = Column(
        UUIDType(),
        primary_key=True,
        default=None,  # Will be set by application
        nullable=False,
    )
    sku_code = Column(
        String(100),
        nullable=False,
        unique=True,
        index=True,
    )
    product_id = Column(
        UUIDType(),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    size = Column(
        String(50),
        nullable=True,
    )
    color = Column(
        String(50),
        nullable=True,
    )
    price = Column(
        Numeric(10, 2),
        nullable=False,
    )
    stock_quantity = Column(
        Integer,
        nullable=False,
        default=0,
    )
    reorder_level = Column(
        Integer,
        nullable=False,
        default=0,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
    deleted_at = Column(
        DateTime,
        nullable=True,
        default=None,
        index=True,
    )
    
    # Check constraints
    __table_args__ = (
        CheckConstraint("price > 0", name="check_price_positive"),
        CheckConstraint("stock_quantity >= 0", name="check_stock_non_negative"),
        CheckConstraint("reorder_level >= 0", name="check_reorder_level_non_negative"),
    )
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"SKUModel(id={self.id}, sku_code='{self.sku_code}', product_id={self.product_id})"

