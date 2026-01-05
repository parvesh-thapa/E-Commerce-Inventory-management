# Category Module Implementation - Design Decisions Explained

## Overview

This document explains the design decisions made while implementing the Category module following Clean Architecture principles.

---

## Architecture Layers

### 1. Domain Layer (`src/domain/`)

#### **Category Entity** (`src/domain/entities/category.py`)

**Decision**: Pure domain entity with no infrastructure dependencies

**Why**:
- ✅ **Independence**: Domain logic is independent of database, frameworks, or external systems
- ✅ **Testability**: Can test business logic without database
- ✅ **Flexibility**: Can change database/ORM without affecting domain
- ✅ **Business Rules**: Validation and business logic live in the entity

**Key Features**:
- Factory method `create()` for creating new categories with validation
- `update()` method that validates and updates fields
- `soft_delete()` and `restore()` methods for soft delete functionality
- Validation in the entity itself (name length, empty checks)

**Example**:
```python
# Business rule: Name cannot be empty
category = Category.create(name="Electronics")  # Validates name
category.update(name="")  # Raises ValueError
```

---

#### **Domain Exceptions** (`src/domain/exceptions/`)

**Decision**: Separate exception hierarchy for domain errors

**Why**:
- ✅ **Clear Error Types**: Each business rule violation has its own exception
- ✅ **Error Mapping**: API layer can map to appropriate HTTP status codes
- ✅ **Separation**: Domain exceptions are independent of HTTP concerns

**Exception Types**:
- `CategoryNotFoundException`: 404 Not Found
- `DuplicateCategoryNameException`: 409 Conflict

**Why Not HTTP Exceptions in Domain?**:
- Domain layer shouldn't know about HTTP
- Same domain logic can be used in CLI, background jobs, etc.
- API layer handles HTTP concerns

---

### 2. Application Layer (`src/application/`)

#### **Repository Interface** (`src/application/interfaces/category_repository.py`)

**Decision**: Define repository interface in application layer, not infrastructure

**Why** (Dependency Inversion Principle):
- ✅ **Dependency Inversion**: Application defines contracts, infrastructure implements
- ✅ **Testability**: Can mock repository interface for service tests
- ✅ **Flexibility**: Can swap implementations (SQL, NoSQL, in-memory)
- ✅ **Clean Architecture**: Inner layers define interfaces, outer layers implement

**Interface Methods**:
- `create()`, `find_by_id()`, `find_by_name()`, `find_all()`, `update()`, `delete()`, `exists_by_name()`

**Why Not Direct Database Access?**:
- Services shouldn't know about SQLAlchemy or database details
- Can swap implementations without changing business logic
- Easier to test (mock the interface)

---

#### **Category Service** (`src/application/services/category_service.py`)

**Decision**: Service layer contains business logic and orchestrates operations

**Why**:
- ✅ **Business Logic**: Centralized place for business rules
- ✅ **Orchestration**: Coordinates between repositories
- ✅ **Transaction Management**: Can handle transactions (future)
- ✅ **Reusability**: Business logic can be reused across different interfaces

**Responsibilities**:
- Create category with duplicate name checking
- Update category with validation
- Delete category (soft delete)
- List categories
- Handle business rule violations

**Why Not Put Logic in Controller?**:
- Controllers are thin - they handle HTTP concerns
- Business logic is reusable (can be called from CLI, background jobs)
- Easier to test (no HTTP dependencies)

**Example**:
```python
# Service handles business logic
async def create_category(name: str) -> Category:
    # Check for duplicate (business rule)
    if await repo.exists_by_name(name):
        raise DuplicateCategoryNameException(name)
    # Create and save
    category = Category.create(name=name)
    return await repo.create(category)
```

---

### 3. Infrastructure Layer (`src/infrastructure/`)

#### **ORM Model** (`src/infrastructure/persistence/models/category_model.py`)

**Decision**: Separate ORM model from domain entity

**Why**:
- ✅ **Separation**: Database structure can differ from domain model
- ✅ **Flexibility**: Can add database-specific fields (indexes, constraints)
- ✅ **Independence**: Domain doesn't depend on SQLAlchemy

**Differences from Domain Entity**:
- ORM model has SQLAlchemy decorators and column definitions
- Domain entity has business logic and validation
- Mapper converts between them

**Why Not Use Domain Entity as ORM Model?**:
- Domain would depend on SQLAlchemy (violates Clean Architecture)
- Database structure may need to differ (e.g., for performance)
- Harder to test domain logic without database

---

#### **Mapper** (`src/infrastructure/persistence/mappers/category_mapper.py`)

**Decision**: Separate mapper to convert between entities and models

**Why**:
- ✅ **Separation**: Clear conversion logic
- ✅ **Maintainability**: Changes to one don't affect the other
- ✅ **Testability**: Can test mapping logic independently

**Alternative Considered**: Mapping in repository
- ❌ Makes repository more complex
- ✅ Separate mapper is cleaner and more testable

---

#### **Repository Implementation** (`src/infrastructure/persistence/repositories/category_repository.py`)

**Decision**: Implement repository interface using SQLAlchemy

**Why**:
- ✅ **Implements Interface**: Follows Dependency Inversion Principle
- ✅ **Database Access**: Handles all database operations
- ✅ **Error Handling**: Converts database errors to domain exceptions

**Key Features**:
- Implements `CategoryRepository` interface
- Uses SQLAlchemy for database queries
- Converts models to entities using mapper
- Handles duplicate name checking

**Why Async?**:
- FastAPI is async, so we use async SQLAlchemy
- Better performance for I/O-bound operations
- Consistent with FastAPI patterns

---

### 4. API Layer (`src/api/`)

#### **DTOs/Schemas** (`src/api/v1/schemas/category.py`)

**Decision**: Separate DTOs from domain entities

**Why**:
- ✅ **API Evolution**: API can change without affecting domain
- ✅ **Validation**: Pydantic provides request/response validation
- ✅ **Security**: Can exclude sensitive fields from responses
- ✅ **Versioning**: Different API versions can have different DTOs

**Request DTOs**:
- `CategoryCreateRequest`: POST request body
- `CategoryUpdateRequest`: PUT request body

**Response DTO**:
- `CategoryResponse`: GET/POST/PUT responses

**Why Not Use Domain Entity Directly?**:
- Domain entity may have fields we don't want to expose
- API validation rules may differ from domain rules
- API structure can evolve independently

---

#### **Controller** (`src/api/v1/controllers/category_controller.py`)

**Decision**: Thin controllers that delegate to services

**Why**:
- ✅ **Separation**: Controllers handle HTTP, services handle business logic
- ✅ **Testability**: Can test controllers with mocked services
- ✅ **Reusability**: Business logic in services can be reused

**Responsibilities**:
- Receive HTTP requests
- Validate request data (via Pydantic)
- Call service layer
- Format responses
- Handle HTTP status codes

**Why Not Put Business Logic Here?**:
- Business logic would be tied to HTTP
- Can't reuse logic in CLI, background jobs, etc.
- Harder to test (need HTTP test client)

---

#### **Routes** (`src/api/v1/routes/categories.py`)

**Decision**: Routes define endpoints and delegate to controllers

**Why**:
- ✅ **Separation**: Routes are just URL definitions
- ✅ **Clarity**: Clear mapping of URLs to controller methods
- ✅ **FastAPI Integration**: Uses FastAPI router and dependency injection

**Route Structure**:
- `POST /api/v1/categories` - Create
- `GET /api/v1/categories` - List
- `GET /api/v1/categories/{id}` - Get by ID
- `PUT /api/v1/categories/{id}` - Update
- `DELETE /api/v1/categories/{id}` - Delete

**Why Separate Routes from Controllers?**:
- Routes are just URL definitions
- Controllers contain request handling logic
- Clearer separation of concerns

---

#### **Error Handler** (`src/api/middleware/error_handler.py`)

**Decision**: Global exception handler that maps domain exceptions to HTTP errors

**Why**:
- ✅ **Consistency**: All errors follow same format
- ✅ **Separation**: Domain doesn't know about HTTP
- ✅ **Centralized**: One place to handle all error mapping

**Error Mapping**:
- `CategoryNotFoundException` → 404 Not Found
- `DuplicateCategoryNameException` → 409 Conflict
- `ValueError` → 400 Bad Request
- Generic exceptions → 500 Internal Server Error

**Why Not Raise HTTP Exceptions in Domain?**:
- Domain shouldn't know about HTTP
- Same domain logic can be used in non-HTTP contexts
- API layer handles HTTP concerns

---

#### **Dependencies** (`src/api/dependencies.py`)

**Decision**: Use FastAPI dependency injection for service/repository setup

**Why**:
- ✅ **Dependency Injection**: FastAPI handles object creation
- ✅ **Testability**: Easy to override dependencies in tests
- ✅ **Lifetime Management**: FastAPI manages object lifetimes

**Dependency Chain**:
```
get_db_session() 
  → get_category_repository(session)
    → get_category_service(repository)
      → get_category_controller(service)
```

**Why Not Create Objects Directly?**:
- Harder to test (can't easily mock)
- Tight coupling
- Dependency injection is cleaner

---

## Key Design Decisions Summary

| Decision | Why | Alternative (Why Not) |
|---------|-----|----------------------|
| **Separate Domain Entity** | Independent of infrastructure, testable | Use ORM model directly (couples domain to database) |
| **Repository Interface** | Dependency inversion, testable | Direct database access (harder to test, swap) |
| **Service Layer** | Centralized business logic | Logic in controller (not reusable, HTTP-coupled) |
| **Separate DTOs** | API can evolve independently | Use domain entity (couples API to domain) |
| **Thin Controllers** | Separation of concerns | Fat controllers (business logic tied to HTTP) |
| **Mapper** | Clear conversion logic | Mapping in repository (more complex) |
| **Global Error Handler** | Consistent error format | Raise HTTP exceptions in domain (domain knows HTTP) |

---

## Error Handling Flow

```
1. Request comes in
   ↓
2. Pydantic validates request (400 if invalid)
   ↓
3. Controller calls service
   ↓
4. Service calls repository
   ↓
5. Repository queries database
   ↓
6. Domain exception raised (e.g., CategoryNotFoundException)
   ↓
7. Exception bubbles up to error handler
   ↓
8. Error handler maps to HTTP status code
   ↓
9. Error response returned to client
```

**Example**:
```python
# Domain raises exception
raise CategoryNotFoundException(category_id)

# Error handler catches it
if isinstance(exc, CategoryNotFoundException):
    status_code = 404
    error_code = "CATEGORY_NOT_FOUND"

# Returns JSON response
{
  "error": {
    "code": "CATEGORY_NOT_FOUND",
    "message": "Category with ID 'xxx' not found"
  }
}
```

---

## Validation Layers

1. **API Layer (Pydantic)**: Request format, field types, length constraints
2. **Domain Layer (Entity)**: Business rules (name cannot be empty, length limits)
3. **Database Layer (Constraints)**: Unique constraints, foreign keys, check constraints

**Why Multiple Layers?**:
- **API Layer**: Fast feedback, clear error messages
- **Domain Layer**: Business rules enforced regardless of API
- **Database Layer**: Data integrity, prevents race conditions

---

## Testing Strategy

### Unit Tests
- **Domain Entities**: Test business logic, validation
- **Services**: Test with mocked repositories
- **Repositories**: Test with test database

### Integration Tests
- **API Endpoints**: Test full flow with real database
- **Error Handling**: Test error responses

---

## Benefits of This Architecture

1. **Maintainability**: Clear separation of concerns
2. **Testability**: Each layer can be tested independently
3. **Flexibility**: Can change infrastructure without affecting domain
4. **Scalability**: Easy to add new features
5. **Production-Ready**: Follows industry best practices

---

**Document Version**: 1.0  
**Status**: Implementation Complete  
**Last Updated**: 2024-01-15

