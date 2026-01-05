# Finalized Technology Stack

## Decision: Python + FastAPI

**Date**: 2024-01-15  
**Status**: ✅ Approved

---

## Complete Technology Stack

### Backend Framework
- **Language**: Python 3.11+
- **Framework**: FastAPI 0.104+
- **ASGI Server**: 
  - Development: Uvicorn
  - Production: Gunicorn + Uvicorn workers

### Database
- **Database**: PostgreSQL 15+
- **ORM**: SQLAlchemy 2.0+ (async)
- **Migrations**: Alembic

### Validation
- **Library**: Pydantic v2
- **Purpose**: Request/response validation, type coercion, error messages

### Testing
- **Framework**: pytest 7.4+
- **Async Testing**: pytest-asyncio
- **HTTP Testing**: httpx (for async API tests)
- **Coverage**: pytest-cov
- **Fixtures**: pytest fixtures

### Code Quality & Tooling
- **Linting**: ruff (fast, modern Python linter)
- **Formatting**: black
- **Type Checking**: mypy (optional, for strict type checking)
- **Import Sorting**: isort (or ruff can handle this)

### API Documentation
- **Auto-generated**: FastAPI OpenAPI/Swagger
- **UI**: Swagger UI (built-in, accessible at `/docs`)
- **Alternative UI**: ReDoc (built-in, accessible at `/redoc`)

### Development Dependencies
- **Environment Management**: python-dotenv
- **Database Connection**: asyncpg (async PostgreSQL driver)
- **HTTP Client**: httpx (for testing)

### Production Dependencies
- **Process Manager**: Gunicorn
- **ASGI Worker**: uvicorn.workers.UvicornWorker
- **Environment**: python-dotenv

---

## Project Structure (Planned)

```
inventory-service/
├── .env.example                 # Environment variables template
├── .gitignore
├── README.md
├── requirements.txt             # Production dependencies
├── requirements-dev.txt         # Development dependencies
├── pyproject.toml              # Project config (black, ruff, mypy)
│
├── alembic/                    # Database migrations
│   ├── versions/
│   └── env.py
├── alembic.ini
│
├── src/
│   ├── __init__.py
│   │
│   ├── api/                    # API Layer
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── dependencies.py    # Shared dependencies (DB session, etc.)
│   │   │
│   │   ├── v1/                # API version 1
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── categories.py
│   │   │   │   ├── products.py
│   │   │   │   └── skus.py
│   │   │   │
│   │   │   ├── controllers/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── category_controller.py
│   │   │   │   ├── product_controller.py
│   │   │   │   └── sku_controller.py
│   │   │   │
│   │   │   └── schemas/       # Pydantic DTOs
│   │   │       ├── __init__.py
│   │   │       ├── category.py
│   │   │       ├── product.py
│   │   │       └── sku.py
│   │   │
│   │   └── middleware/
│   │       ├── __init__.py
│   │       ├── error_handler.py
│   │       └── validation.py
│   │
│   ├── application/            # Application/Service Layer
│   │   ├── __init__.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── category_service.py
│   │   │   ├── product_service.py
│   │   │   └── sku_service.py
│   │   │
│   │   └── interfaces/        # Repository interfaces (ports)
│   │       ├── __init__.py
│   │       ├── category_repository.py
│   │       ├── product_repository.py
│   │       └── sku_repository.py
│   │
│   ├── domain/                # Domain Layer
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── category.py
│   │   │   ├── product.py
│   │   │   └── sku.py
│   │   │
│   │   ├── value_objects/
│   │   │   ├── __init__.py
│   │   │   ├── price.py
│   │   │   └── quantity.py
│   │   │
│   │   └── exceptions/
│   │       ├── __init__.py
│   │       ├── domain_exceptions.py
│   │       └── base_exceptions.py
│   │
│   └── infrastructure/        # Infrastructure Layer
│       ├── __init__.py
│       ├── database/
│       │   ├── __init__.py
│       │   ├── base.py        # SQLAlchemy base
│       │   ├── session.py     # Database session management
│       │   └── config.py      # Database configuration
│       │
│       └── persistence/       # Repository implementations
│           ├── __init__.py
│           ├── category_repository.py
│           ├── product_repository.py
│           └── sku_repository.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # pytest configuration, fixtures
│   │
│   ├── unit/
│   │   ├── domain/
│   │   ├── application/
│   │   └── api/
│   │
│   ├── integration/
│   │   ├── test_categories.py
│   │   ├── test_products.py
│   │   └── test_skus.py
│   │
│   └── e2e/
│       └── test_api_flows.py
│
└── docs/
    ├── ARCHITECTURE_DESIGN.md
    ├── TECH_STACK_COMPARISON.md
    └── API_DOCUMENTATION.md (to be generated)
```

---

## Key Dependencies

### Production Dependencies (`requirements.txt`)
```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy[asyncio]>=2.0.23
alembic>=1.12.0
asyncpg>=0.29.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
python-dotenv>=1.0.0
```

### Development Dependencies (`requirements-dev.txt`)
```
pytest>=7.4.3
pytest-asyncio>=0.21.1
pytest-cov>=4.1.0
httpx>=0.25.0
black>=23.11.0
ruff>=0.1.6
mypy>=1.7.0
```

---

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/inventory_db

# Application
APP_NAME=Inventory Management Service
APP_VERSION=1.0.0
DEBUG=False

# API
API_V1_PREFIX=/api/v1
```

---

## Development Workflow

1. **Setup**
   ```bash
   python -m venv venv
   source venv/bin/activate  # or `venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

2. **Database Setup**
   ```bash
   # Create database
   createdb inventory_db
   
   # Run migrations
   alembic upgrade head
   ```

3. **Run Development Server**
   ```bash
   uvicorn src.api.main:app --reload
   ```

4. **Run Tests**
   ```bash
   pytest
   pytest --cov=src tests/
   ```

5. **Code Quality**
   ```bash
   # Format code
   black src/ tests/
   
   # Lint code
   ruff check src/ tests/
   
   # Type check
   mypy src/
   ```

---

## Production Deployment

### Using Gunicorn + Uvicorn
```bash
gunicorn src.api.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

### Docker (Recommended)
- Dockerfile for containerization
- docker-compose.yml for local development with PostgreSQL

---

## Next Steps

1. ✅ **Stack Decision**: Python + FastAPI (Complete)
2. ⏭️ **Project Setup**: Initialize project structure
3. ⏭️ **Database Schema**: Create SQLAlchemy models
4. ⏭️ **API Implementation**: Build REST endpoints
5. ⏭️ **Testing**: Write comprehensive tests
6. ⏭️ **Documentation**: Generate API docs

---

## Notes

- All code will follow clean architecture principles
- Async/await will be used throughout for I/O operations
- Type hints will be used for better code quality
- Pydantic models for all request/response validation
- Soft deletes for audit trail
- Comprehensive error handling with standardized responses

---

**Ready to proceed with implementation!** 🚀

