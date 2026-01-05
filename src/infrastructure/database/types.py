"""
Database type utilities for cross-database compatibility.

Provides types that work with both PostgreSQL and SQLite.
"""

from sqlalchemy import String, TypeDecorator
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from uuid import UUID as PyUUID


class UUIDType(TypeDecorator):
    """
    UUID type that works with both PostgreSQL and SQLite.
    
    Uses native UUID in PostgreSQL, String in SQLite.
    """
    
    impl = String
    cache_ok = True
    
    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        else:
            # SQLite and others use String
            return dialect.type_descriptor(String(36))
    
    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            # Convert UUID to string for SQLite
            if isinstance(value, PyUUID):
                return str(value)
            return value
    
    def process_result_value(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            # Convert string to UUID for SQLite
            if isinstance(value, str):
                return PyUUID(value)
            return value

