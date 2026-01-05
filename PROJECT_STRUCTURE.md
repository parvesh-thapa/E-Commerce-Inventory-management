# Project Structure - E-commerce Inventory Management Service

## Overview

This document defines the complete folder structure for a production-grade backend following Clean Architecture principles. Each folder's responsibility is clearly explained.

---

## Root Directory Structure

```
inventory-service/
├── .env.example                 # Environment variables template
├── .env                         # Environment variables (gitignored)
├── .gitignore                   # Git ignore rules
├── .python-version              # Python version (for pyenv)
├── README.md                    # Project documentation
├── requirements.txt             # Production dependencies
├── requirements-dev.txt          # Development dependencies
├── pytest.ini                   # Pytest configuration
├── run_tests.py                 # Test runner script
├── verify_tests.py              # Test verification script
├── test_db_connection.py        # Database connection test script
├── simple_db_test.py            # Simple database test script
├── inventory.db                  # SQLite database file (development)
│
├── # Documentation files (in root)
├── README.md                    # Project documentation
├── PROJECT_STRUCTURE.md         # This file
├── TEST_SUMMARY.md              # Test suite summary
├── DATABASE_SETUP.md            # Database setup guide
├── ARCHITECTURE_DESIGN.md       # Architecture design document
├── API_DESIGN.md                # API design document
├── DOMAIN_MODEL_DESIGN.md       # Domain model design
├── TECH_STACK_COMPARISON.md     # Tech stack comparison
├── FINALIZED_STACK.md           # Finalized tech stack
├── SEARCH_FILTER_PAGINATION_DESIGN.md  # Search/filter/pagination design
├── UNIT_TESTING_STRATEGY.md     # Unit testing strategy
│
├── # Note: alembic/ and alembic.ini can be added when migrations are needed
│
├── scripts/                     # Utility scripts
│   └── init_db.py             # Database initialization script
│
├── src/                         # Source code
│   ├── __init__.py
│   │
│   ├── api/                     # API Layer (Presentation)
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI application entry point
│   │   ├── dependencies.py     # Shared dependencies (DB session, etc.)
│   │   │
│   │   ├── v1/                 # API version 1
│   │   │   ├── __init__.py
│   │   │   │
│   │   │   ├── routes/         # Route definitions
│   │   │   │   ├── __init__.py
│   │   │   │   ├── categories.py
│   │   │   │   ├── products.py
│   │   │   │   └── skus.py
│   │   │   │
│   │   │   ├── controllers/    # Request handlers (business logic coordination)
│   │   │   │   ├── __init__.py
│   │   │   │   ├── category_controller.py
│   │   │   │   ├── product_controller.py
│   │   │   │   └── sku_controller.py
│   │   │   │
│   │   │   └── schemas/        # Pydantic DTOs (Request/Response models)
│   │   │       ├── __init__.py
│   │   │       ├── category.py
│   │   │       ├── product.py
│   │   │       ├── sku.py
│   │   │       └── common.py    # Common schemas (pagination, errors)
│   │   │
│   │   └── middleware/         # Request/Response middleware
│   │       ├── __init__.py
│   │       ├── error_handler.py
│   │       ├── request_logging.py
│   │       └── validation.py
│   │
│   ├── application/             # Application Layer (Use Cases)
│   │   ├── __init__.py
│   │   │
│   │   ├── services/           # Business logic services
│   │   │   ├── __init__.py
│   │   │   ├── category_service.py
│   │   │   ├── product_service.py
│   │   │   └── sku_service.py
│   │   │
│   │   └── interfaces/         # Repository interfaces (ports)
│   │       ├── __init__.py
│   │       ├── category_repository.py
│   │       ├── product_repository.py
│   │       └── sku_repository.py
│   │
│   ├── domain/                  # Domain Layer (Business Logic)
│   │   ├── __init__.py
│   │   │
│   │   ├── entities/           # Domain entities
│   │   │   ├── __init__.py
│   │   │   ├── category.py
│   │   │   ├── product.py
│   │   │   └── sku.py
│   │   │
│   │   ├── value_objects/      # Value objects
│   │   │   ├── __init__.py
│   │   │   ├── price.py
│   │   │   └── quantity.py
│   │   │
│   │   └── exceptions/         # Domain exceptions
│   │       ├── __init__.py
│   │       ├── base_exceptions.py
│   │       └── domain_exceptions.py
│   │
│   │   # Note: value_objects/ not implemented (using Python types directly)
│   │
│   └── infrastructure/          # Infrastructure Layer (External Concerns)
│       ├── __init__.py
│       │
│       ├── database/            # Database configuration
│       │   ├── __init__.py
│       │   ├── base.py         # SQLAlchemy base
│       │   ├── session.py      # Database session management
│       │   ├── config.py       # Database configuration
│       │   └── types.py        # Cross-database type utilities (UUID support)
│       │
│       └── persistence/        # Repository implementations (adapters)
│           ├── __init__.py
│           ├── models/         # SQLAlchemy ORM models
│           │   ├── __init__.py
│           │   ├── category_model.py
│           │   ├── product_model.py
│           │   └── sku_model.py
│           │
│           ├── repositories/   # Repository implementations
│           │   ├── __init__.py
│           │   ├── category_repository.py
│           │   ├── product_repository.py
│           │   └── sku_repository.py
│           │
│           └── mappers/        # Entity <-> Model mappers
│               ├── __init__.py
│               ├── category_mapper.py
│               ├── product_mapper.py
│               └── sku_mapper.py
│
├── tests/                       # Test suite
│   ├── __init__.py
│   ├── conftest.py            # Pytest configuration, fixtures
│   │
│   ├── unit/                   # Unit tests
│   │   ├── __init__.py
│   │   ├── domain/
│   │   │   ├── test_category.py
│   │   │   ├── test_product.py
│   │   │   └── test_sku.py
│   │   │
│   │   ├── application/
│   │   │   ├── test_category_service.py
│   │   │   ├── test_product_service.py
│   │   │   └── test_sku_service.py
│   │   │
│   │   └── infrastructure/
│   │       └── persistence/
│   │           ├── test_category_repository.py
│   │           ├── test_product_repository.py
│   │           └── test_sku_repository.py
│   │
│   ├── integration/            # Integration tests
│   │   ├── __init__.py
│   │   ├── test_categories_api.py
│   │   ├── test_products_api.py
│   │   ├── test_skus_api.py
│   │   └── test_search_filter_pagination.py
│   │
│   └── e2e/                    # End-to-end tests
│       ├── __init__.py
│       └── test_complete_flows.py
│
└── # Documentation files are in root directory (see above)
```

---

## Folder Responsibilities

### 1. Root Level Files

#### `.env.example` & `.env`
**Responsibility**: Environment variable configuration
- **`.env.example`**: Template showing required environment variables
- **`.env`**: Actual environment variables (gitignored, not committed)
- Contains: Database URLs, API keys, feature flags, etc.

#### `.gitignore`
**Responsibility**: Git ignore rules
- Excludes: `.env`, `__pycache__/`, `.pytest_cache/`, `*.pyc`, `venv/`, etc.

#### `requirements.txt` & `requirements-dev.txt`
**Responsibility**: Python dependency management
- **`requirements.txt`**: Production dependencies (FastAPI, SQLAlchemy, etc.)
- **`requirements-dev.txt`**: Development dependencies (pytest, black, ruff, etc.)

#### `pyproject.toml`
**Responsibility**: Project configuration
- Tool configurations: `black`, `ruff`, `mypy`
- Project metadata: name, version, description
- Build system configuration

#### `pytest.ini`
**Responsibility**: Pytest configuration
- Test discovery patterns
- Coverage settings
- Markers and fixtures

#### `alembic.ini`
**Responsibility**: Database migration configuration
- Database connection settings
- Migration script location
- Migration template settings

---

### 2. `alembic/` - Database Migrations

**Responsibility**: Database schema version control

#### `alembic/versions/`
- **Purpose**: Migration script files
- **Contains**: Sequential migration files (e.g., `001_initial_schema.py`)
- **Responsibility**: Define schema changes (CREATE, ALTER, DROP)

#### `alembic/env.py`
- **Purpose**: Alembic environment setup
- **Responsibility**: Configure database connection, import models, set up migration context

#### `alembic/script.py.mako`
- **Purpose**: Migration file template
- **Responsibility**: Template for generating new migration files

---

### 3. `src/` - Source Code

#### `src/api/` - API Layer (Presentation Layer)

**Overall Responsibility**: Handle HTTP requests/responses, input validation, error formatting

##### `src/api/main.py`
- **Purpose**: FastAPI application entry point
- **Responsibility**:
  - Create FastAPI app instance
  - Register routes
  - Configure middleware
  - Set up CORS, exception handlers
  - Include API version routers

##### `src/api/dependencies.py`
- **Purpose**: Shared dependencies for dependency injection
- **Responsibility**:
  - Database session dependency
  - Get current user (if auth added later)
  - Common dependencies used across routes

##### `src/api/v1/routes/`
- **Purpose**: Route definitions (URL patterns)
- **Responsibility**:
  - Define HTTP endpoints (GET, POST, PUT, DELETE, PATCH)
  - Map URLs to controller methods
  - Define query parameters, path parameters
  - Register routes with FastAPI router

**Example**: `categories.py` defines routes like:
- `GET /api/v1/categories`
- `POST /api/v1/categories`
- `GET /api/v1/categories/{id}`

##### `src/api/v1/controllers/`
- **Purpose**: Request handlers (coordinate between API and services)
- **Responsibility**:
  - Receive HTTP requests
  - Validate request data (using Pydantic schemas)
  - Call application services
  - Format responses
  - Handle HTTP status codes
  - Transform domain exceptions to HTTP errors

**Key Principle**: Controllers are thin - they delegate business logic to services

##### `src/api/v1/schemas/`
- **Purpose**: Pydantic DTOs (Data Transfer Objects)
- **Responsibility**:
  - Define request schemas (input validation)
  - Define response schemas (output formatting)
  - Request/response serialization
  - Field validation rules
  - Type coercion

**Example**: `category.py` contains:
- `CreateCategoryRequest` - POST request body
- `UpdateCategoryRequest` - PUT request body
- `CategoryResponse` - GET response body
- `CategoryListResponse` - List response with pagination

##### `src/api/middleware/`
- **Purpose**: Request/response processing middleware
- **Responsibility**:
  - **`error_handler.py`**: Global exception handler, format errors consistently, maps domain exceptions to HTTP responses
  - **Note**: `request_logging.py` and `validation.py` can be added as needed

---

#### `src/application/` - Application Layer (Use Cases)

**Overall Responsibility**: Business logic, orchestration, use case implementation

##### `src/application/services/`
- **Purpose**: Business logic services
- **Responsibility**:
  - Implement business use cases
  - Coordinate between repositories
  - Apply business rules
  - Handle transactions
  - Transform domain entities to DTOs (if needed)
  - Validate business constraints

**Key Principle**: Services contain business logic, not data access

**Example**: `category_service.py` contains:
- `create_category()` - Business logic for creating category
- `update_category()` - Business logic for updating
- `delete_category()` - Business logic for deletion (check for products)
- `list_categories()` - Business logic for listing

##### `src/application/interfaces/`
- **Purpose**: Repository interfaces (ports in Hexagonal Architecture)
- **Responsibility**:
  - Define contracts for data access
  - Abstract data access from business logic
  - Enable dependency inversion
  - Allow easy testing (mock repositories)

**Key Principle**: Domain/Application layers define interfaces, Infrastructure implements them

**Example**: `category_repository.py` defines:
```python
class CategoryRepository(ABC):
    @abstractmethod
    async def create(self, category: Category) -> Category:
        pass
    
    @abstractmethod
    async def find_by_id(self, id: UUID) -> Optional[Category]:
        pass
```

---

#### `src/domain/` - Domain Layer (Business Logic Core)

**Overall Responsibility**: Core business entities, rules, and logic (no external dependencies)

##### `src/domain/entities/`
- **Purpose**: Domain entities (business objects)
- **Responsibility**:
  - Represent core business concepts
  - Contain business logic and rules
  - Enforce invariants
  - No database concerns (pure Python classes)

**Key Principle**: Entities are independent of infrastructure

**Example**: `category.py` contains:
- `Category` class with business methods
- Validation logic
- Business rule enforcement

##### `src/domain/value_objects/`
- **Purpose**: Value objects (immutable, no identity)
- **Responsibility**:
  - Represent concepts without identity (Price, Quantity)
  - Encapsulate validation
  - Immutable objects

**Example**: `price.py` contains:
- `Price` class with validation (must be > 0, 2 decimal places)
- Cannot be modified after creation

##### `src/domain/exceptions/`
- **Purpose**: Domain-specific exceptions
- **Responsibility**:
  - Define business exception types
  - Clear error messages
  - Exception hierarchy

**Example**: `domain_exceptions.py` contains:
- `CategoryNotFoundException`
- `DuplicateCategoryNameException`
- `CategoryHasProductsException`

---

#### `src/infrastructure/` - Infrastructure Layer (External Concerns)

**Overall Responsibility**: External system integrations, database access, third-party services

##### `src/infrastructure/database/`
- **Purpose**: Database configuration and session management
- **Responsibility**:
  - **`base.py`**: SQLAlchemy declarative base
  - **`session.py`**: Database session factory, connection management
  - **`config.py`**: Database connection configuration, connection string

##### `src/infrastructure/persistence/models/`
- **Purpose**: SQLAlchemy ORM models (database representation)
- **Responsibility**:
  - Define database table structure
  - Map to database tables
  - Define relationships (foreign keys)
  - Database-specific concerns (indexes, constraints)

**Key Principle**: Separate from domain entities (can have different structure)

##### `src/infrastructure/persistence/repositories/`
- **Purpose**: Repository implementations (adapters)
- **Responsibility**:
  - Implement repository interfaces from `application/interfaces/`
  - Database queries (SQLAlchemy)
  - Convert between ORM models and domain entities
  - Handle database-specific logic

**Key Principle**: Implements interfaces defined in application layer

##### `src/infrastructure/persistence/mappers/`
- **Purpose**: Convert between domain entities and ORM models
- **Responsibility**:
  - Map domain entities → ORM models (for saving)
  - Map ORM models → domain entities (for loading)
  - Handle differences between domain and persistence models

**Alternative**: Can be done in repositories, but separate mappers improve separation

---

### 4. `tests/` - Test Suite

**Overall Responsibility**: Comprehensive test coverage

##### `tests/conftest.py`
- **Purpose**: Pytest configuration and shared fixtures
- **Responsibility**:
  - Database test fixtures
  - Test client setup
  - Mock data factories
  - Test database configuration

##### `tests/unit/`
- **Purpose**: Unit tests (isolated, fast)
- **Responsibility**:
  - Test individual components in isolation
  - Mock dependencies
  - Test business logic
  - Test domain entities
  - Test services with mocked repositories
  - Test controllers with mocked services

**Structure**: Mirrors `src/` structure
- `tests/unit/domain/` - Test domain entities (Category, Product, SKU)
- `tests/unit/application/` - Test services (with mocked repositories)
- `tests/unit/api/` - Test controllers (with mocked services)
- **Note**: Repository tests can be added in `tests/unit/infrastructure/` if needed

##### `tests/integration/` (Planned)
- **Purpose**: Integration tests (test components together)
- **Responsibility**:
  - Test API endpoints with real database
  - Test service + repository integration
  - Test search, filter, pagination
  - Test error handling

**Key Difference**: Uses real database (test database), not mocks
**Status**: Not yet implemented, can be added as needed

##### `tests/e2e/` (Planned)
- **Purpose**: End-to-end tests (full flow)
- **Responsibility**:
  - Test complete user flows
  - Test multiple endpoints together
  - Test real-world scenarios

**Example**: Create category → Create product → Create SKU → List products
**Status**: Not yet implemented, can be added as needed

---

### 5. `docs/` - Documentation

**Responsibility**: Project documentation
- Architecture decisions
- API documentation
- Design documents
- Setup guides

---

## Layer Dependencies (Clean Architecture)

```
┌─────────────────────────────────────┐
│         API Layer                   │  ← Depends on Application
│  (Controllers, Routes, Schemas)     │
└──────────────┬──────────────────────┘
               │
               ↓
┌─────────────────────────────────────┐
│      Application Layer              │  ← Depends on Domain
│  (Services, Repository Interfaces)  │
└──────────────┬──────────────────────┘
               │
               ↓
┌─────────────────────────────────────┐
│         Domain Layer                │  ← No dependencies
│  (Entities, Value Objects, Exceptions)│
└──────────────────────────────────────┘
               ↑
               │
┌──────────────┴──────────────────────┐
│      Infrastructure Layer            │  ← Implements Application interfaces
│  (Repositories, ORM Models, Database)│
└──────────────────────────────────────┘
```

**Key Principles**:
1. **Dependency Inversion**: Inner layers (Domain) have no dependencies on outer layers
2. **Interface Segregation**: Application defines interfaces, Infrastructure implements
3. **Separation of Concerns**: Each layer has a single responsibility

---

## File Naming Conventions

### Python Files
- **Snake case**: `category_service.py`, `product_repository.py`
- **Descriptive**: Clear what the file contains

### Classes
- **Pascal case**: `CategoryService`, `ProductRepository`, `CategoryResponse`

### Functions/Methods
- **Snake case**: `create_category()`, `find_by_id()`, `list_products()`

### Constants
- **UPPER_SNAKE_CASE**: `MAX_PAGE_SIZE`, `DEFAULT_PAGE_SIZE`

---

## Key Design Decisions

### 1. Separation of Domain and Persistence Models
- **Domain entities**: Pure Python, business logic
- **ORM models**: Database structure, SQLAlchemy
- **Mappers**: Convert between them

**Why**: Domain stays independent of database, easier to test, change database without changing domain

### 2. Repository Pattern
- **Interfaces in Application layer**: Define contracts
- **Implementations in Infrastructure layer**: Database-specific code

**Why**: Dependency inversion, easy to mock for testing, can swap implementations

### 3. Service Layer
- **Services contain business logic**: Not just pass-through
- **Services use repositories**: Not direct database access

**Why**: Centralized business logic, easier to test, reusable

### 4. Controllers are Thin
- **Controllers coordinate**: Don't contain business logic
- **Delegation to services**: Controllers call services

**Why**: Separation of concerns, business logic reusable, easier to test

### 5. DTOs (Schemas) Separate from Entities
- **Schemas**: API request/response format
- **Entities**: Domain representation

**Why**: API can evolve independently, different validation rules, security

---

## Testing Strategy

### Unit Tests
- **Location**: `tests/unit/`
- **Scope**: Individual components
- **Dependencies**: Mocked
- **Speed**: Fast
- **Coverage**: Business logic, domain rules

### Integration Tests
- **Location**: `tests/integration/`
- **Scope**: Components working together
- **Dependencies**: Real database (test DB)
- **Speed**: Medium
- **Coverage**: API endpoints, repository queries

### E2E Tests
- **Location**: `tests/e2e/`
- **Scope**: Complete flows
- **Dependencies**: Full stack
- **Speed**: Slow
- **Coverage**: User scenarios

---

## Benefits of This Structure

1. **Maintainability**: Clear separation of concerns
2. **Testability**: Easy to mock and test each layer
3. **Scalability**: Easy to add new features
4. **Flexibility**: Can change infrastructure without affecting domain
5. **Team Collaboration**: Clear ownership of each layer
6. **Production-Ready**: Follows industry best practices

---

**Document Version**: 1.0  
**Status**: Ready for Implementation  
**Last Updated**: 2024-01-15

