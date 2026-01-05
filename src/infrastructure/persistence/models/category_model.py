"""
Category ORM model.

SQLAlchemy model representing the categories table.
This is separate from the domain entity to maintain
separation between domain and infrastructure.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import Column, String, Text, DateTime

from src.infrastructure.database.base import Base
from src.infrastructure.database.types import UUIDType


class CategoryModel(Base):
    """
    Category database model.
    
    Maps to the 'categories' table in PostgreSQL.
    """
    
    __tablename__ = "categories"
    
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
        unique=True,
        index=True,
    )
    description = Column(
        Text,
        nullable=True,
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
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"CategoryModel(id={self.id}, name='{self.name}')"

