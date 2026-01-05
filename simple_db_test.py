"""Simple database test with explicit output."""

import sys
import asyncio

# Force output
sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy import text
from src.infrastructure.database.base import Base
from src.infrastructure.database.session import engine
from src.infrastructure.database.config import db_settings

# Import all models
from src.infrastructure.persistence.models.category_model import CategoryModel
from src.infrastructure.persistence.models.product_model import ProductModel
from src.infrastructure.persistence.models.sku_model import SKUModel


async def test():
    print("Starting database test...", flush=True)
    print(f"Database URL: {db_settings.database_url}", flush=True)
    
    try:
        print("Testing connection...", flush=True)
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("Connection OK!", flush=True)
        
        print("Creating tables...", flush=True)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("Tables created!", flush=True)
        
        print("SUCCESS!", flush=True)
    except Exception as e:
        print(f"ERROR: {e}", flush=True)
        import traceback
        traceback.print_exc()
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(test())

