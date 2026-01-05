# E-commerce Inventory Management Service

A production-grade REST API for managing e-commerce inventory with Categories, Products, and SKUs.

## 🚀 Features

- **Category Management**: Create, read, update, and delete product categories
- **Product Management**: Full CRUD operations with search, filtering, and pagination
- **SKU Management**: Manage stock keeping units with price and inventory tracking
- **Search & Filter**: Search products by name, filter by category
- **Pagination**: Efficient pagination for large datasets
- **Soft Delete**: Preserve data with soft delete functionality
- **Validation**: Multi-layer validation (API, Domain, Database)
- **Error Handling**: Standardized error responses
- **Auto Documentation**: OpenAPI/Swagger documentation

## 🏗️ Architecture

This project follows **Clean Architecture** principles with clear separation of concerns:

```
┌─────────────────────────────────────┐
│         API Layer                   │  ← Controllers, Routes, DTOs
└──────────────┬──────────────────────┘
               │
               ↓
┌─────────────────────────────────────┐
│      Application Layer              │  ← Services, Repository Interfaces
└──────────────┬──────────────────────┘
               │
               ↓
┌─────────────────────────────────────┐
│         Domain Layer                │  ← Entities, Business Rules
└──────────────────────────────────────┘
               ↑
               │
┌──────────────┴──────────────────────┐
│      Infrastructure Layer            │  ← Repositories, Database, ORM
└──────────────────────────────────────┘
```

## 🛠️ Technology Stack

- **Language**: Python 3.11+
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 15+ (or SQLite for development)
- **ORM**: SQLAlchemy 2.0+ (async)
- **Validation**: Pydantic v2
- **Testing**: pytest + pytest-asyncio
- **Database Drivers**: asyncpg (PostgreSQL), aiosqlite (SQLite)

## 📋 Prerequisites

- Python 3.11 or higher
- PostgreSQL 15 or higher
- pip (Python package manager)

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Assignment_1
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the root directory (optional - defaults to SQLite):

```env
# Database (defaults to SQLite if not set)
DATABASE_URL=sqlite+aiosqlite:///./inventory.db
# Or for PostgreSQL:
# DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/inventory_db

# Application
APP_NAME=Inventory Management Service
APP_VERSION=1.0.0
DEBUG=True

# API
API_V1_PREFIX=/api/v1
```

**Note**: The application defaults to SQLite for easy development. See `DATABASE_SETUP.md` for PostgreSQL setup.

### 5. Initialize Database

```bash
# Initialize database tables (creates inventory.db for SQLite)
python test_db_connection.py

# Or use the initialization script
python scripts/init_db.py
```

**Note**: For PostgreSQL, create the database first:
```bash
createdb inventory_db
```

## 🚀 Running the Application

### Development Mode

```bash
# Run with auto-reload
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Production Mode

```bash
# Using Gunicorn with Uvicorn workers
gunicorn src.api.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

## 🧪 Running Tests

The project includes comprehensive unit tests for all modules (Category, Product, SKU) covering:
- **Domain Layer**: Business logic and validation
- **Application Layer**: Service orchestration
- **API Layer**: HTTP request/response handling

### Run All Tests

```bash
# Using pytest directly
pytest

# Or using the test runner script
python run_tests.py
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```

Coverage report will be generated in `htmlcov/index.html`

### Run Specific Test Files

```bash
# Domain tests
pytest tests/unit/domain/

# Service tests
pytest tests/unit/application/

# Controller tests
pytest tests/unit/api/

# Specific module
pytest tests/unit/domain/test_category.py
pytest tests/unit/application/test_product_service.py
pytest tests/unit/api/test_sku_controller.py
```

### Run Specific Test Classes or Functions

```bash
# Run specific test class
pytest tests/unit/domain/test_category.py::TestCategoryCreate

# Run specific test function
pytest tests/unit/domain/test_category.py::TestCategoryCreate::test_create_with_valid_name_and_description
```

### Run with Verbose Output

```bash
pytest -v          # Verbose
pytest -vv         # Very verbose
pytest -s          # Show print statements
```

### Test Statistics

- **Total Test Files**: 9 (3 domain, 3 application, 3 API)
- **Test Coverage**: Comprehensive coverage of all business logic, validation, error handling, and API contracts
- **Test Framework**: pytest + pytest-asyncio
- **Mocking**: unittest.mock for dependency isolation

See `TEST_SUMMARY.md` for detailed test coverage information.

## 📚 API Documentation

### Interactive Documentation

Once the application is running, access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

#### Categories

```
GET    /api/v1/categories              # List all categories
GET    /api/v1/categories/{id}         # Get category by ID
POST   /api/v1/categories              # Create category
PUT    /api/v1/categories/{id}         # Update category
DELETE /api/v1/categories/{id}         # Delete category
```

#### Products

```
GET    /api/v1/products                # List products (search, filter, pagination)
GET    /api/v1/products/{id}           # Get product by ID
POST   /api/v1/products                # Create product
PUT    /api/v1/products/{id}           # Update product
DELETE /api/v1/products/{id}           # Delete product
GET    /api/v1/products/{id}/skus      # List SKUs for product
POST   /api/v1/products/{id}/skus      # Create SKU for product
```

#### SKUs

```
GET    /api/v1/skus/{id}               # Get SKU by ID
PUT    /api/v1/skus/{id}               # Update SKU
PATCH  /api/v1/skus/{id}/stock         # Update stock quantity
DELETE /api/v1/skus/{id}               # Delete SKU
```

### Example Requests

#### Create Category

```bash
curl -X POST "http://localhost:8000/api/v1/categories" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Electronics",
    "description": "Electronic devices and accessories"
  }'
```

#### Create Product

```bash
curl -X POST "http://localhost:8000/api/v1/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15",
    "description": "Latest iPhone model",
    "category_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

#### List Products with Search and Filter

```bash
curl "http://localhost:8000/api/v1/products?category_id=550e8400-e29b-41d4-a716-446655440000&search=iPhone&page=1&page_size=20"
```

#### Create SKU

```bash
curl -X POST "http://localhost:8000/api/v1/products/770e8400-e29b-41d4-a716-446655440000/skus" \
  -H "Content-Type: application/json" \
  -d '{
    "sku_code": "IPHONE15-128GB-BLACK",
    "price": "999.99",
    "stock_quantity": 50,
    "reorder_level": 10,
    "size": "128GB",
    "color": "Black"
  }'
```

## 📁 Project Structure

```
Assignment_1/
├── src/                        # Source code
│   ├── api/                    # API Layer
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── dependencies.py    # Dependency injection
│   │   ├── middleware/        # Error handling
│   │   └── v1/
│   │       ├── controllers/   # Request handlers
│   │       ├── routes/         # Route definitions
│   │       └── schemas/        # Pydantic DTOs
│   │
│   ├── application/            # Application Layer
│   │   ├── services/          # Business logic
│   │   └── interfaces/        # Repository interfaces
│   │
│   ├── domain/                # Domain Layer
│   │   ├── entities/         # Business entities
│   │   └── exceptions/       # Domain exceptions
│   │
│   └── infrastructure/        # Infrastructure Layer
│       ├── database/         # DB config, session, types
│       └── persistence/     # Repositories, models, mappers
│
├── tests/                      # Test suite
│   ├── unit/                  # Unit tests
│   │   ├── domain/           # Domain entity tests
│   │   ├── application/       # Service tests
│   │   └── api/               # Controller tests
│   └── conftest.py            # Shared fixtures
│
├── scripts/                    # Utility scripts
│   └── init_db.py            # Database initialization
│
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
├── pytest.ini                 # Pytest configuration
├── run_tests.py               # Test runner script
├── inventory.db                # SQLite database (development)
│
├── # Documentation files
├── README.md                   # This file
├── PROJECT_STRUCTURE.md         # Detailed project structure
├── TEST_SUMMARY.md             # Test suite summary
├── DATABASE_SETUP.md           # Database setup guide
└── [Other design documents]    # Architecture, API, domain design docs
```

See `PROJECT_STRUCTURE.md` for detailed folder responsibilities and explanations.

## 🔍 Code Quality

### Formatting

```bash
# Format code with Black
black src/ tests/

# Check formatting
black --check src/ tests/
```

### Linting

```bash
# Lint code with Ruff
ruff check src/ tests/

# Auto-fix linting issues
ruff check --fix src/ tests/
```

### Type Checking

```bash
# Type check with mypy
mypy src/
```

## 🗄️ Database Migrations

### Create Migration

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Review the generated migration file
# Edit if needed in alembic/versions/
```

### Apply Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show current migration
alembic current
```

## 🐳 Docker (Coming Soon)

Docker setup will be available for easy deployment and development.

## 🧩 Development Workflow

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Follow clean architecture principles
   - Write tests for new features
   - Update documentation

3. **Run Tests**
   ```bash
   pytest
   ```

4. **Format & Lint**
   ```bash
   black src/ tests/
   ruff check src/ tests/
   mypy src/
   ```

5. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: description of changes"
   ```

## 📖 Key Design Decisions

### Clean Architecture
- **Separation of Concerns**: Each layer has a single responsibility
- **Dependency Inversion**: Domain layer has no dependencies on infrastructure
- **Repository Pattern**: Abstract data access behind interfaces
- **DTO Pattern**: Separate API contracts from domain entities

### Database Design
- **UUIDs**: Used for all primary keys (security, scalability)
- **Soft Delete**: Preserves audit trail
- **Constraints**: Database-level validation (foreign keys, unique, check)
- **Indexes**: Optimized for common queries

### API Design
- **RESTful**: Follows REST principles
- **Versioning**: API versioned (`/api/v1`)
- **Pagination**: Standard pagination format
- **Error Handling**: Consistent error response format

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
pg_isready

# Test connection
psql -h localhost -U user -d inventory_db
```

### Import Errors

```bash
# Ensure virtual environment is activated
# Ensure you're in the project root directory
# Reinstall dependencies
pip install -r requirements.txt
```

### Port Already in Use

```bash
# Change port in uvicorn command
uvicorn src.api.main:app --reload --port 8001
```

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./inventory.db` (SQLite) |
| | | `postgresql+asyncpg://user:password@localhost:5432/inventory_db` (PostgreSQL) |
| `APP_NAME` | Application name | `Inventory Management Service` |
| `APP_VERSION` | Application version | `1.0.0` |
| `DEBUG` | Debug mode | `False` |
| `API_V1_PREFIX` | API version prefix | `/api/v1` |

**Note**: The application defaults to SQLite for easy development. Set `DATABASE_URL` to use PostgreSQL.

## 🤝 Contributing

1. Follow the existing code structure
2. Write tests for new features
3. Update documentation
4. Follow PEP 8 style guide (enforced by Black)
5. Add type hints to all functions

## 📄 License

[Add your license here]

## 👥 Authors

[Add author information here]

## 🙏 Acknowledgments

- FastAPI for the excellent framework
- SQLAlchemy for the powerful ORM
- Pydantic for robust validation

---

**Version**: 1.0.0  
**Last Updated**: 2024-01-15

