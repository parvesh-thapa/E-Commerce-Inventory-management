"""
Product ORM model.

SQLAlchemy model representing the products table.
This is separate from the domain entity to maintain
separation between domain and infrastructure.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from src.infrastructure.database.base import Base
from src.infrastructure.database.types import UUIDType


class ProductModel(Base):
    """
    Product database model.
    
    Maps to the 'products' table in PostgreSQL.
    """
    
    __tablename__ = "products"
    
    # Columns
    id = Column(
        UUIDType(),
        primary_key=True,
        default=None,  # Will be set by application
        nullable=False,
    )
    name = Column(
        String(255),
        nullable=False,
        index=True,
    )
    description = Column(
        Text,
        nullable=True,
    )
    category_id = Column(
        UUIDType(),
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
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
    
    # Relationships (optional, for eager loading)
    # category = relationship("CategoryModel", back_populates="products")
    
    # Composite unique constraint: name unique within category
    # Note: SQLite doesn't support partial indexes, so we'll handle uniqueness at application level
    __table_args__ = (
        Index(
            "idx_products_category_name",
            "category_id",
            "name",
            unique=True,
        ),
    )
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"ProductModel(id={self.id}, name='{self.name}', category_id={self.category_id})"

