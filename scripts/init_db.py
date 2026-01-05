"""
Database initialization script.

Creates all database tables if they don't exist.
Run this script once to set up the database schema.

Usage:
    python scripts/init_db.py
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from src.infrastructure.database.base import Base
from src.infrastructure.database.session import engine
from src.infrastructure.database.config import db_settings

# Import all models so SQLAlchemy can discover them
from src.infrastructure.persistence.models.category_model import CategoryModel
from src.infrastructure.persistence.models.product_model import ProductModel
from src.infrastructure.persistence.models.sku_model import SKUModel


async def init_database():
    """
    Initialize database by creating all tables.
    """
    print(f"Connecting to database: {db_settings.database_url.split('@')[-1]}")
    
    try:
        # Test connection
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        print("✓ Database connection successful")
        
        # Create all tables
        print("Creating database tables...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        print("✓ Database tables created successfully")
        print("\nTables created:")
        for table_name in Base.metadata.tables.keys():
            print(f"  - {table_name}")
        
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure PostgreSQL is running")
        print("2. Check DATABASE_URL in .env file")
        print("3. Ensure the database exists")
        print(f"   Current DATABASE_URL: {db_settings.database_url}")
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_database())

