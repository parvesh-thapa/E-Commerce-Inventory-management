# E-commerce Inventory Management Service - Architecture Design

## 1. Clean Architecture Proposal

### 1.1 Layered Architecture Structure

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer (REST)                      │
│  - Request/Response DTOs                                 │
│  - HTTP Status Codes                                     │
│  - Input Validation                                      │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                 Application Layer                        │
│  - Use Cases / Service Layer                             │
│  - Business Logic                                        │
│  - Transaction Management                                │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                  Domain Layer                            │
│  - Entity Models (Category, Product, SKU)                │
│  - Domain Rules & Validations                            │
│  - Value Objects                                         │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│              Infrastructure Layer                        │
│  - Repository Implementations                            │
│  - Database Access                                       │
│  - External Service Integrations                         │
└─────────────────────────────────────────────────────────┘
```

### 1.2 Directory Structure

```
inventory-service/
├── src/
│   ├── api/                    # REST API layer
│   │   ├── controllers/        # Request handlers
│   │   ├── dtos/               # Data Transfer Objects
│   │   ├── middleware/         # Request validation, error handling
│   │   └── routes/             # Route definitions
│   │
│   ├── application/            # Application/Use Case layer
│   │   ├── services/           # Business logic services
│   │   ├── usecases/           # Specific use cases
│   │   └── interfaces/         # Repository interfaces (ports)
│   │
│   ├── domain/                 # Domain layer
│   │   ├── entities/           # Category, Product, SKU entities
│   │   ├── valueobjects/       # Value objects (Price, Quantity, etc.)
│   │   └── exceptions/         # Domain exceptions
│   │
│   └── infrastructure/         # Infrastructure layer
│       ├── persistence/        # Repository implementations
│       ├── database/           # DB config, migrations
│       └── external/           # External service clients
│
├── tests/
│   ├── unit/                   # Unit tests
│   ├── integration/            # Integration tests
│   └── e2e/                    # End-to-end tests
│
└── docs/                       # API documentation
```

### 1.3 Key Principles

- **Separation of Concerns**: Each layer has a single responsibility
- **Dependency Inversion**: Domain layer has no dependencies on infrastructure
- **Repository Pattern**: Abstract data access behind interfaces
- **DTO Pattern**: Separate API contracts from domain entities
- **Single Responsibility**: Each service/class does one thing well

---

## 2. Technology Stack & Justification

### 2.1 Recommended Stack

#### **Backend Framework: Node.js + Express.js / Python + FastAPI**

**Option A: Node.js + Express.js + TypeScript**
- ✅ Fast development cycle
- ✅ Strong ecosystem for REST APIs
- ✅ TypeScript provides type safety
- ✅ Excellent async/await support
- ✅ Large community and libraries
- ❌ Runtime type checking limitations

**Option B: Python + FastAPI**
- ✅ Excellent for rapid development
- ✅ Built-in API documentation (OpenAPI/Swagger)
- ✅ Strong typing with Pydantic
- ✅ Great for data-heavy operations
- ✅ Easy to test
- ❌ Performance slightly slower than Node.js

**Recommendation: Python + FastAPI** (for production-grade, maintainable code)

#### **Database: PostgreSQL**
- ✅ ACID compliance (critical for inventory)
- ✅ Strong relational data integrity
- ✅ Excellent JSON support for flexible schemas
- ✅ Mature, battle-tested
- ✅ Great for complex queries and relationships
- ✅ Supports transactions and constraints

#### **ORM/Query Builder: SQLAlchemy (Python) or Prisma (Node.js)**
- ✅ Type-safe database access
- ✅ Migration management
- ✅ Relationship handling
- ✅ Query optimization

#### **Validation: Pydantic (Python) or Zod (Node.js)**
- ✅ Runtime validation
- ✅ Type coercion
- ✅ Clear error messages
- ✅ Schema generation

#### **Testing: pytest (Python) or Jest (Node.js)**
- ✅ Comprehensive testing framework
- ✅ Fixtures and mocking
- ✅ Coverage reporting

#### **API Documentation: OpenAPI/Swagger**
- ✅ Auto-generated from code
- ✅ Interactive API explorer
- ✅ Contract-first approach

### 2.2 Final Recommendation

**Primary Stack:**
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Database**: PostgreSQL 15+
- **ORM**: SQLAlchemy 2.0+
- **Validation**: Pydantic v2
- **Testing**: pytest + pytest-asyncio
- **API Docs**: FastAPI auto-generated OpenAPI

**Justification:**
1. FastAPI provides automatic OpenAPI docs, validation, and async support
2. Python's readability aids maintainability
3. PostgreSQL ensures data integrity for inventory operations
4. SQLAlchemy offers mature ORM with excellent relationship handling
5. Pydantic provides robust validation with clear error messages

---

## 3. Validation & Error Handling

### 3.1 Validation Strategy

#### **Three-Layer Validation:**

1. **API Layer (Input Validation)**
   - Validate request DTOs using Pydantic
   - Check required fields, types, formats
   - Validate business constraints (e.g., quantity > 0)
   - Return 400 Bad Request with detailed errors

2. **Domain Layer (Business Rules)**
   - Validate domain invariants
   - Check business rules (e.g., cannot delete category with products)
   - Throw domain exceptions

3. **Database Layer (Data Integrity)**
   - Foreign key constraints
   - Unique constraints
   - Check constraints (e.g., stock_quantity >= 0)
   - Transaction rollback on violations

### 3.2 Error Handling Architecture

```python
# Error Hierarchy
BaseException
├── DomainException          # Business rule violations
│   ├── CategoryNotFoundException
│   ├── ProductNotFoundException
│   ├── SKUNotFoundException
│   ├── InvalidStockOperationException
│   └── BusinessRuleViolationException
│
├── ValidationException      # Input validation errors
│   └── InvalidInputException
│
└── InfrastructureException  # Database, external service errors
    ├── DatabaseException
    └── ExternalServiceException
```

### 3.3 Error Response Format

```json
{
  "error": {
    "code": "PRODUCT_NOT_FOUND",
    "message": "Product with ID '123' not found",
    "details": {
      "product_id": "123",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  }
}
```

### 3.4 HTTP Status Code Mapping

- **200 OK**: Successful GET, PUT, PATCH
- **201 Created**: Successful POST
- **204 No Content**: Successful DELETE
- **400 Bad Request**: Validation errors, malformed requests
- **404 Not Found**: Resource doesn't exist
- **409 Conflict**: Business rule violation (e.g., duplicate SKU)
- **422 Unprocessable Entity**: Business logic errors
- **500 Internal Server Error**: Unexpected server errors

### 3.5 Validation Examples

**Request Validation:**
```python
# Pydantic model for Product creation
class CreateProductDTO(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    category_id: UUID
    price: Decimal = Field(..., gt=0)
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Product name cannot be empty')
        return v.strip()
```

**Domain Validation:**
```python
# Domain entity validation
class Product:
    def update_stock(self, quantity: int):
        if quantity < 0:
            raise InvalidStockOperationException(
                "Stock quantity cannot be negative"
            )
        # Business rule: Check if operation is allowed
        self.stock_quantity = quantity
```

---

## 4. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client (Admin)                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/REST
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      API Gateway / Load Balancer                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    REST API Layer (FastAPI)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Category    │  │   Product    │  │     SKU      │          │
│  │  Controller  │  │  Controller  │  │  Controller  │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                 │                 │                   │
│  ┌──────▼─────────────────▼─────────────────▼───────┐          │
│  │         Request Validation (Pydantic)            │          │
│  └──────────────────────┬────────────────────────────┘          │
└─────────────────────────┼───────────────────────────────────────┘
                          │
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                  Application Service Layer                       │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │ CategoryService  │  │  ProductService  │                    │
│  └────────┬─────────┘  └────────┬─────────┘                    │
│           │                      │                               │
│  ┌────────▼──────────────────────▼─────────┐                    │
│  │         SKUService                      │                    │
│  └──────────────────┬──────────────────────┘                    │
└─────────────────────┼───────────────────────────────────────────┘
                      │
                      │ (Repository Interfaces)
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                      Domain Layer                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Category    │  │   Product    │  │     SKU      │          │
│  │   Entity     │  │    Entity    │  │   Entity     │          │
│  └──────────────┘  └──────┬───────┘  └──────┬───────┘          │
│                           │                  │                   │
│                    (has many)         (belongs to)              │
└─────────────────────────────────────────────────────────────────┘
                      │
                      │ (Repository Implementations)
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                  Infrastructure Layer                             │
│  ┌──────────────────────────────────────────────────────┐      │
│  │         Repository Implementations                    │      │
│  │  - CategoryRepository                                 │      │
│  │  - ProductRepository                                  │      │
│  │  - SKURepository                                      │      │
│  └──────────────────────┬────────────────────────────────┘      │
│                         │                                        │
│  ┌──────────────────────▼────────────────────────────────┐      │
│  │              SQLAlchemy ORM                           │      │
│  └──────────────────────┬────────────────────────────────┘      │
└─────────────────────────┼────────────────────────────────────────┘
                          │
                          │ SQL
                          │
┌─────────────────────────▼────────────────────────────────────────┐
│                    PostgreSQL Database                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  categories  │  │   products   │  │     skus     │          │
│  └──────────────┘  └──────┬───────┘  └──────┬───────┘          │
│                           │                  │                   │
│                    (FK: category_id)  (FK: product_id)          │
└──────────────────────────────────────────────────────────────────┘
```

---

## 5. Edge Cases & Risks

### 5.1 Critical Edge Cases

#### **Category Management**
- ❗ **Deleting a category with products**
  - **Risk**: Orphaned products or data integrity violation
  - **Solution**: Soft delete or prevent deletion (return 409 Conflict)
  - **Trade-off**: Soft delete adds complexity but preserves data

- ❗ **Circular category references** (if hierarchical categories added later)
  - **Risk**: Infinite loops in category trees
  - **Solution**: Validate parent-child relationships

#### **Product Management**
- ❗ **Deleting a product with active SKUs**
  - **Risk**: Orphaned SKUs or constraint violations
  - **Solution**: Cascade delete or prevent deletion
  - **Trade-off**: Cascade delete loses data; prevention requires manual cleanup

- ❗ **Concurrent product updates**
  - **Risk**: Lost updates, race conditions
  - **Solution**: Optimistic locking (version field) or database transactions
  - **Trade-off**: Optimistic locking requires retry logic

- ❗ **Product name uniqueness within category**
  - **Risk**: Duplicate products in same category
  - **Solution**: Unique constraint on (category_id, name)
  - **Trade-off**: May be too restrictive if business allows duplicates

#### **SKU Management**
- ❗ **SKU code uniqueness**
  - **Risk**: Duplicate SKU codes across products
  - **Solution**: Global unique constraint on SKU code
  - **Trade-off**: Must ensure uniqueness at application level

- ❗ **Stock quantity going negative**
  - **Risk**: Invalid inventory state
  - **Solution**: Check constraint in DB + domain validation
  - **Trade-off**: May need to allow negative for backorders (business decision)

- ❗ **Concurrent stock updates**
  - **Risk**: Stock overselling, race conditions
  - **Solution**: Database transactions with row-level locking
  - **Trade-off**: May cause contention under high load

- ❗ **Deleting SKU with existing stock**
  - **Risk**: Data loss or constraint violation
  - **Solution**: Soft delete or prevent deletion
  - **Trade-off**: Soft delete requires filtering in queries

#### **Data Integrity**
- ❗ **Orphaned records**
  - **Risk**: Products without categories, SKUs without products
  - **Solution**: Foreign key constraints with appropriate CASCADE rules
  - **Trade-off**: CASCADE DELETE may be too aggressive

- ❗ **Bulk operations failures**
  - **Risk**: Partial updates causing inconsistent state
  - **Solution**: Transaction boundaries, rollback on failure
  - **Trade-off**: Large transactions may lock tables

### 5.2 Performance Risks

- ❗ **N+1 Query Problem**
  - **Risk**: Loading products with categories causes multiple queries
  - **Solution**: Eager loading (SQLAlchemy joinedload/selectinload)
  - **Trade-off**: May load unnecessary data

- ❗ **Large result sets**
  - **Risk**: Loading all products/SKUs causes memory issues
  - **Solution**: Pagination (limit/offset or cursor-based)
  - **Trade-off**: Offset pagination slow on large datasets

- ❗ **Missing database indexes**
  - **Risk**: Slow queries on category_id, product_id, SKU code
  - **Solution**: Index foreign keys and frequently queried fields
  - **Trade-off**: Indexes slow down writes

### 5.3 Business Logic Risks

- ❗ **Price changes affecting existing orders**
  - **Risk**: Historical price data lost
  - **Solution**: Store price in SKU, consider price history table
  - **Trade-off**: Additional complexity for audit trail

- ❗ **Category restructuring**
  - **Risk**: Moving products between categories breaks reports
  - **Solution**: Audit log or event sourcing (if needed)
  - **Trade-off**: Significant architectural complexity

### 5.4 API Design Risks

- ❗ **Inconsistent error responses**
  - **Risk**: Difficult for clients to handle errors
  - **Solution**: Standardized error response format
  - **Trade-off**: None, this is a best practice

- ❗ **Missing pagination**
  - **Risk**: API returns too much data, slow responses
  - **Solution**: Always paginate list endpoints
  - **Trade-off**: Slightly more complex client code

- ❗ **Versioning**
  - **Risk**: Breaking changes affect clients
  - **Solution**: API versioning (e.g., /v1/products)
  - **Trade-off**: Maintaining multiple versions

---

## 6. Trade-offs Review

### 6.1 Architecture Trade-offs

| Decision | Pros | Cons | Recommendation |
|----------|------|------|----------------|
| **Layered vs Microservices** | Simple, easy to test, low latency | Monolithic, harder to scale independently | **Layered** - Start simple, extract services later if needed |
| **SQL vs NoSQL** | ACID, relationships, data integrity | Less flexible schema | **SQL (PostgreSQL)** - Inventory needs consistency |
| **Synchronous vs Async** | Simpler code, easier debugging | May block on I/O | **Async (FastAPI)** - Better performance, non-blocking |
| **ORM vs Raw SQL** | Type safety, migrations, relationships | Performance overhead, learning curve | **ORM (SQLAlchemy)** - Productivity and safety |

### 6.2 Data Model Trade-offs

| Decision | Pros | Cons | Recommendation |
|----------|------|------|----------------|
| **Soft Delete vs Hard Delete** | Preserves history, audit trail | More complex queries, storage | **Soft Delete** - Critical for inventory audit |
| **Normalized vs Denormalized** | Data integrity, no redundancy | More joins, slower reads | **Normalized** - Start normalized, denormalize if needed |
| **Price in SKU vs Separate Table** | Simple, fast queries | Hard to track price history | **Price in SKU** - Add history table later if needed |

### 6.3 API Design Trade-offs

| Decision | Pros | Cons | Recommendation |
|----------|------|------|----------------|
| **RESTful vs GraphQL** | Simple, cacheable, standard | Over/under-fetching | **REST** - Meets requirements, simpler |
| **Pagination: Offset vs Cursor** | Simple, stateless | Slow on large datasets | **Offset** - Start simple, migrate to cursor if needed |
| **Bulk Operations** | Efficient, fewer requests | Complex error handling | **Support bulk** - Use transactions |

### 6.4 Testing Trade-offs

| Decision | Pros | Cons | Recommendation |
|----------|------|------|----------------|
| **Unit vs Integration Tests** | Fast, isolated | May miss integration issues | **Both** - Unit for logic, integration for flows |
| **Test Database: In-memory vs PostgreSQL** | Fast tests | May miss DB-specific issues | **PostgreSQL** - Use test containers or separate DB |
| **Mock vs Real Dependencies** | Fast, isolated | May miss real behavior | **Mock external, real DB** - Balance speed and realism |

---

## 7. Data Model Design

### 7.1 Entity Relationships

```
Category (1) ──< (N) Product (1) ──< (N) SKU
```

### 7.2 Database Schema (Proposed)

```sql
-- Categories Table
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL  -- Soft delete
);

-- Products Table
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category_id UUID NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,  -- Soft delete
    UNIQUE(category_id, name)  -- Product name unique within category
);

-- SKUs Table
CREATE TABLE skus (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku_code VARCHAR(100) NOT NULL UNIQUE,  -- Global uniqueness
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    size VARCHAR(50),
    color VARCHAR(50),
    price DECIMAL(10, 2) NOT NULL CHECK (price > 0),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    reorder_level INTEGER DEFAULT 0 CHECK (reorder_level >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL  -- Soft delete
);

-- Indexes for performance
CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_skus_product_id ON skus(product_id);
CREATE INDEX idx_skus_sku_code ON skus(sku_code);
CREATE INDEX idx_categories_deleted_at ON categories(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_products_deleted_at ON products(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_skus_deleted_at ON skus(deleted_at) WHERE deleted_at IS NULL;
```

### 7.3 Key Design Decisions

1. **UUIDs for IDs**: Better for distributed systems, no sequential leaks
2. **Soft Deletes**: Preserve audit trail, allow recovery
3. **CASCADE DELETE**: SKUs deleted when product deleted (business decision)
4. **RESTRICT DELETE**: Prevent category deletion if products exist
5. **Check Constraints**: Enforce business rules at DB level
6. **Partial Indexes**: Optimize queries that filter by deleted_at

---

## 8. API Endpoints (Proposed)

### 8.1 Category Endpoints

```
GET    /api/v1/categories              # List all categories
GET    /api/v1/categories/{id}         # Get category by ID
POST   /api/v1/categories              # Create category
PUT    /api/v1/categories/{id}         # Update category
DELETE /api/v1/categories/{id}         # Delete category (soft delete)
```

### 8.2 Product Endpoints

```
GET    /api/v1/products                # List products (with pagination, filters)
GET    /api/v1/products/{id}           # Get product by ID
POST   /api/v1/products                # Create product
PUT    /api/v1/products/{id}           # Update product
DELETE /api/v1/products/{id}           # Delete product (soft delete)
GET    /api/v1/categories/{id}/products # Get products by category
```

### 8.3 SKU Endpoints

```
GET    /api/v1/skus                    # List SKUs (with pagination, filters)
GET    /api/v1/skus/{id}               # Get SKU by ID
POST   /api/v1/skus                    # Create SKU
PUT    /api/v1/skus/{id}               # Update SKU
PATCH  /api/v1/skus/{id}/stock         # Update stock quantity
DELETE /api/v1/skus/{id}               # Delete SKU (soft delete)
GET    /api/v1/products/{id}/skus      # Get SKUs by product
```

---

## 9. Next Steps

1. **Review and approve** this architecture design
2. **Set up project structure** with recommended stack
3. **Implement database migrations** (Alembic for SQLAlchemy)
4. **Create domain entities** with business rules
5. **Implement repositories** with SQLAlchemy
6. **Build API layer** with FastAPI
7. **Add comprehensive tests** (unit + integration)
8. **Set up CI/CD** pipeline
9. **Document API** (auto-generated OpenAPI docs)

---

## 10. Questions for Clarification

Before implementation, consider:

1. **Business Rules**:
   - Can a product exist without SKUs?
   - Should stock quantity be allowed to go negative (backorders)?
   - What happens to orders if a product/SKU is deleted?

2. **Performance Requirements**:
   - Expected load (requests per second)?
   - Expected data volume (products, SKUs)?
   - Response time requirements?

3. **Additional Features**:
   - Search functionality?
   - Filtering and sorting?
   - Bulk operations?
   - Stock alerts (low stock notifications)?

4. **Deployment**:
   - Cloud provider preference?
   - Containerization (Docker)?
   - Database hosting preference?

---

**Document Version**: 1.0  
**Last Updated**: 2024-01-15  
**Status**: Ready for Review

