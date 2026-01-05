"""
SQLAlchemy base and declarative base.

This is the base class for all ORM models.
"""

from sqlalchemy.ext.declarative import declarative_base

# Create declarative base for ORM models
Base = declarative_base()

