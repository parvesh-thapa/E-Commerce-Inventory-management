# Database Setup Guide

## Quick Setup

The application requires PostgreSQL to be running. Follow these steps:

### 1. Install PostgreSQL

If you don't have PostgreSQL installed:
- Download from: https://www.postgresql.org/download/
- Or use Docker: `docker run --name postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=inventory_db -p 5432:5432 -d postgres:15`

### 2. Create Database

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE inventory_db;

-- Create user (optional, or use default postgres user)
CREATE USER inventory_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE inventory_db TO inventory_user;
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/inventory_db
DEBUG=True
```

**Replace:**
- `postgres` with your PostgreSQL username
- `password` with your PostgreSQL password
- `localhost:5432` if your PostgreSQL is on a different host/port
- `inventory_db` with your database name

### 4. Initialize Database Tables

Run the initialization script:

```bash
python test_db_connection.py
```

Or manually create tables using SQLAlchemy:

```python
python -c "
import asyncio
from src.infrastructure.database.base import Base
from src.infrastructure.database.session import engine
from src.infrastructure.persistence.models.category_model import CategoryModel
from src.infrastructure.persistence.models.product_model import ProductModel
from src.infrastructure.persistence.models.sku_model import SKUModel

async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()

asyncio.run(init())
"
```

### 5. Verify Setup

Test the connection:

```bash
python test_db_connection.py
```

You should see:
```
✓ Database connection successful
✓ Tables created successfully
```

## Troubleshooting

### Error: "relation does not exist"
**Solution:** Run the database initialization script to create tables.

### Error: "connection refused" or "could not connect"
**Solutions:**
1. Check if PostgreSQL is running: `pg_isready` or check Windows services
2. Verify DATABASE_URL in `.env` file
3. Check firewall settings
4. Ensure PostgreSQL is listening on the correct port (default: 5432)

### Error: "database does not exist"
**Solution:** Create the database:
```sql
CREATE DATABASE inventory_db;
```

### Error: "password authentication failed"
**Solution:** Check your DATABASE_URL credentials match your PostgreSQL setup.

## Using SQLite for Development (Alternative)

If you want to use SQLite instead of PostgreSQL for quick testing:

1. Update `src/infrastructure/database/config.py`:
```python
database_url: str = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./inventory.db"  # SQLite
)
```

2. Install SQLite driver:
```bash
pip install aiosqlite
```

3. Note: SQLite has limitations and is not recommended for production.

