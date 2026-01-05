"""Test database connection and table creation."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from src.infrastructure.database.base import Base
from src.infrastructure.database.session import engine
from src.infrastructure.database.config import db_settings

# Import all models
from src.infrastructure.persistence.models.category_model import CategoryModel
from src.infrastructure.persistence.models.product_model import ProductModel
from src.infrastructure.persistence.models.sku_model import SKUModel


async def test_connection():
    """Test database connection and create tables."""
    print("=" * 60)
    print("Database Initialization")
    print("=" * 60)
    print(f"\nDatabase URL: {db_settings.database_url}")
    print("\nStep 1: Testing database connection...")
    
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            if row and row[0] == 1:
                print("✓ Database connection successful")
            else:
                print("✗ Database connection test failed")
                return
    except Exception as e:
        print(f"✗ Database connection failed: {type(e).__name__}: {e}")
        print("\nPossible issues:")
        print("1. PostgreSQL is not running")
        print("2. Database does not exist")
        print("3. Incorrect credentials in DATABASE_URL")
        print("4. Network/firewall issues")
        return
    
    print("\nStep 2: Creating database tables...")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✓ Tables created successfully")
        
        print("\nCreated tables:")
        for table_name in sorted(Base.metadata.tables.keys()):
            print(f"  - {table_name}")
            
    except Exception as e:
        print(f"✗ Error creating tables: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await engine.dispose()
        print("\n✓ Database connection closed")


if __name__ == "__main__":
    asyncio.run(test_connection())

