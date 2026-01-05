# Domain Model Design - E-commerce Inventory Management Service

## Overview

This document defines the domain model for the three core entities: **Category**, **Product**, and **SKU**. Each design decision is explained with rationale for production-grade implementation.

---

## 1. Category Entity

### 1.1 Entity Definition

```python
class Category:
    id: UUID                    # Primary key
    name: str                   # Category name (required, unique)
    description: Optional[str]   # Optional description
    created_at: datetime        # Audit: creation timestamp
    updated_at: datetime        # Audit: last update timestamp
    deleted_at: Optional[datetime]  # Soft delete timestamp
```

### 1.2 Design Decisions

#### **ID: UUID (not auto-increment integer)**
**Decision**: Use UUID v4 as primary key

**Rationale**:
- ✅ **Security**: No sequential ID leaks (prevents enumeration attacks)
- ✅ **Distributed Systems**: Works well if we scale horizontally later
- ✅ **No Collisions**: Globally unique, no coordination needed
- ✅ **Privacy**: Doesn't reveal business metrics (e.g., "we have 1000 products")
- ❌ Trade-off: Slightly larger storage and index size (acceptable)

#### **Name: Required String with Constraints**
**Decision**: `name: str` with validation (min_length=1, max_length=255)

**Rationale**:
- ✅ **Required**: Every category must have a name (business rule)
- ✅ **Length Limit**: Prevents database bloat, enforces reasonable naming
- ✅ **Uniqueness**: Category names must be unique globally (business rule)
- ✅ **Trimmed**: Leading/trailing whitespace removed (data quality)

**Validation Rules**:
- Cannot be empty or whitespace-only
- Maximum 255 characters (database VARCHAR limit)
- Must be unique across all categories

#### **Description: Optional String**
**Decision**: `description: Optional[str]` with max_length=1000

**Rationale**:
- ✅ **Optional**: Not all categories need descriptions (flexibility)
- ✅ **Length Limit**: Prevents abuse, reasonable for descriptions
- ✅ **Nullable**: Allows categories without descriptions

#### **Timestamps: Created, Updated, Deleted**
**Decision**: Include `created_at`, `updated_at`, and `deleted_at` (soft delete)

**Rationale**:
- ✅ **Audit Trail**: Track when records are created/modified
- ✅ **Soft Delete**: Preserve data for audit, allow recovery
- ✅ **Compliance**: May be required for business/legal reasons
- ✅ **Analytics**: Can analyze historical data

**Implementation**:
- `created_at`: Set once on creation, never updated
- `updated_at`: Updated on every modification
- `deleted_at`: NULL when active, set to timestamp when deleted

---

## 2. Product Entity

### 2.1 Entity Definition

```python
class Product:
    id: UUID                    # Primary key
    name: str                   # Product name (required)
    description: Optional[str]  # Optional description
    category_id: UUID           # Foreign key to Category
    created_at: datetime        # Audit: creation timestamp
    updated_at: datetime        # Audit: last update timestamp
    deleted_at: Optional[datetime]  # Soft delete timestamp
```

### 2.2 Design Decisions

#### **ID: UUID**
**Decision**: Use UUID v4 (same rationale as Category)

#### **Name: Required String**
**Decision**: `name: str` with validation (min_length=1, max_length=255)

**Rationale**:
- ✅ **Required**: Every product must have a name
- ✅ **Length Limit**: Database and UX constraints
- ✅ **Uniqueness Constraint**: Product name must be unique **within a category**
  - Example: "iPhone 15" can exist in "Electronics" and "Mobile Phones" (if hierarchical)
  - For flat categories: "iPhone 15" can only exist once per category
- ✅ **Business Rule**: Prevents duplicate products in same category

**Validation Rules**:
- Cannot be empty or whitespace-only
- Maximum 255 characters
- Unique within category (composite unique constraint: `(category_id, name)`)

#### **Description: Optional String**
**Decision**: `description: Optional[str]` with max_length=2000

**Rationale**:
- ✅ **Optional**: Products may not need descriptions initially
- ✅ **Longer Limit**: Products need more descriptive text than categories
- ✅ **Flexibility**: Can add rich descriptions later

#### **Category ID: Required Foreign Key**
**Decision**: `category_id: UUID` - required, references Category.id

**Rationale**:
- ✅ **Required**: Every product must belong to a category (business rule)
- ✅ **Foreign Key Constraint**: Database enforces referential integrity
- ✅ **Cascade Rules**: 
  - **ON DELETE RESTRICT**: Cannot delete category if products exist
  - Prevents orphaned products
  - Forces explicit category management

**Business Rules**:
- Product cannot exist without a category
- Cannot delete category if it has products (return 409 Conflict)
- Category must exist before creating product (return 404 if not found)

#### **Timestamps: Same as Category**
**Decision**: Include `created_at`, `updated_at`, `deleted_at`

**Rationale**: Same as Category (audit trail, soft delete)

---

## 3. SKU Entity

### 3.1 Entity Definition

```python
class SKU:
    id: UUID                    # Primary key
    sku_code: str              # SKU code (required, globally unique)
    product_id: UUID           # Foreign key to Product
    size: Optional[str]        # Optional size variant
    color: Optional[str]        # Optional color variant
    price: Decimal             # Price (required, > 0)
    stock_quantity: int        # Current stock (required, >= 0)
    reorder_level: int         # Reorder threshold (default: 0, >= 0)
    created_at: datetime       # Audit: creation timestamp
    updated_at: datetime       # Audit: last update timestamp
    deleted_at: Optional[datetime]  # Soft delete timestamp
```

### 3.2 Design Decisions

#### **ID: UUID**
**Decision**: Use UUID v4 (same rationale as Category/Product)

#### **SKU Code: Globally Unique String**
**Decision**: `sku_code: str` - required, globally unique, max_length=100

**Rationale**:
- ✅ **Required**: Every SKU must have a code (business identifier)
- ✅ **Global Uniqueness**: SKU codes must be unique across all products
  - Example: "IPHONE15-128GB-BLACK" can only exist once
  - Prevents confusion in inventory systems
- ✅ **Business Identifier**: SKU code is how inventory systems identify items
- ✅ **Length Limit**: Reasonable for SKU codes (typically 10-50 chars)

**Validation Rules**:
- Cannot be empty or whitespace-only
- Maximum 100 characters
- Globally unique (unique constraint in database)
- Typically uppercase, alphanumeric with hyphens/underscores

**Example Formats**:
- `IPHONE15-128GB-BLACK`
- `TSHIRT-M-L-RED`
- `BOOK-ISBN-1234567890`

#### **Product ID: Required Foreign Key**
**Decision**: `product_id: UUID` - required, references Product.id

**Rationale**:
- ✅ **Required**: Every SKU must belong to a product
- ✅ **Cascade Rules**:
  - **ON DELETE CASCADE**: If product is deleted, delete all SKUs
  - Makes sense: SKUs are variants of a product, not standalone
- ✅ **Business Rule**: SKU is a variant of a product (size, color, etc.)

**Business Rules**:
- SKU cannot exist without a product
- Deleting a product deletes all its SKUs (cascade)
- Product must exist before creating SKU

#### **Size and Color: Optional Variant Attributes**
**Decision**: `size: Optional[str]`, `color: Optional[str]` - both optional

**Rationale**:
- ✅ **Flexibility**: Not all products have size/color variants
  - Books: no size/color
  - Electronics: may have color but no size
  - Clothing: both size and color
- ✅ **Optional**: Allows products without variants
- ✅ **Future Extensibility**: Can add more variant attributes later (material, style, etc.)

**Alternative Considered**: Variant table (normalized)
- ❌ Rejected: Over-engineering for MVP
- ✅ Current: Simple, flexible, easy to query
- Can refactor to variant table later if needed

#### **Price: Decimal (not Float)**
**Decision**: `price: Decimal` - required, must be > 0, precision: 10 digits, 2 decimal places

**Rationale**:
- ✅ **Precision**: Floats have rounding errors (e.g., 0.1 + 0.2 = 0.30000000000000004)
- ✅ **Financial Accuracy**: Critical for pricing (no rounding errors)
- ✅ **Database Type**: Maps to `DECIMAL(10,2)` in PostgreSQL
- ✅ **Validation**: Must be positive (business rule: no free/negative prices)

**Example**: `99.99` (not `99.989999999`)

**Validation Rules**:
- Required field
- Must be > 0
- Maximum 2 decimal places
- Maximum value: 99999999.99 (10 digits total)

#### **Stock Quantity: Integer**
**Decision**: `stock_quantity: int` - required, must be >= 0

**Rationale**:
- ✅ **Integer**: Stock is counted in whole units (no fractional inventory)
- ✅ **Non-Negative**: Cannot have negative stock (unless business allows backorders)
- ✅ **Required**: Always need to know current stock level
- ✅ **Business Rule**: Prevents invalid inventory states

**Validation Rules**:
- Required field
- Must be >= 0 (check constraint in database)
- Integer type (no decimals)

**Edge Case Consideration**:
- **Backorders**: If business allows negative stock for backorders, we'd need to:
  - Remove the >= 0 constraint
  - Add business logic to handle negative stock
  - For now: **>= 0** (can be changed later)

#### **Reorder Level: Integer**
**Decision**: `reorder_level: int` - default 0, must be >= 0

**Rationale**:
- ✅ **Inventory Management**: Triggers alerts when stock <= reorder_level
- ✅ **Default 0**: If not set, no automatic reorder alerts
- ✅ **Non-Negative**: Logical constraint
- ✅ **Optional in Practice**: Can be set later, not required on creation

**Business Logic**:
- When `stock_quantity <= reorder_level`: Trigger low stock alert
- Default 0 means no automatic alerts unless explicitly set

#### **Timestamps: Same as Other Entities**
**Decision**: Include `created_at`, `updated_at`, `deleted_at`

**Rationale**: Same as Category/Product (audit trail, soft delete)

---

## 4. Relationships Summary

### 4.1 Category → Products (1:N)

```
Category (1) ──< (N) Product
```

**Relationship Type**: One-to-Many

**Database Implementation**:
- Foreign key: `products.category_id` → `categories.id`
- Constraint: `ON DELETE RESTRICT`
- Index: `idx_products_category_id` on `products.category_id`

**Business Rules**:
- Category can have zero or more products
- Product must belong to exactly one category
- Cannot delete category if it has products (prevent orphaned products)

**Why RESTRICT (not CASCADE)**:
- ✅ **Data Integrity**: Prevents accidental data loss
- ✅ **Business Logic**: Deleting a category should be explicit
- ✅ **Audit**: Preserves historical data
- ❌ Trade-off: Requires explicit product deletion first

### 4.2 Product → SKUs (1:N)

```
Product (1) ──< (N) SKU
```

**Relationship Type**: One-to-Many

**Database Implementation**:
- Foreign key: `skus.product_id` → `products.id`
- Constraint: `ON DELETE CASCADE`
- Index: `idx_skus_product_id` on `skus.product_id`

**Business Rules**:
- Product can have zero or more SKUs
- SKU must belong to exactly one product
- Deleting a product deletes all its SKUs (cascade)

**Why CASCADE (not RESTRICT)**:
- ✅ **Logical Dependency**: SKUs are variants of a product, not standalone
- ✅ **Data Consistency**: No orphaned SKUs without a product
- ✅ **Business Logic**: If product is deleted, variants should be too
- ❌ Trade-off: Cannot recover SKUs if product is accidentally deleted (mitigated by soft delete)

---

## 5. Domain Rules & Validations

### 5.1 Category Domain Rules

1. **Name Uniqueness**: Category name must be unique globally
2. **Name Required**: Cannot create category without name
3. **Deletion Rule**: Cannot delete category if it has active products
4. **Soft Delete**: Deleted categories are marked, not removed

### 5.2 Product Domain Rules

1. **Name Uniqueness**: Product name must be unique within category
2. **Name Required**: Cannot create product without name
3. **Category Required**: Product must belong to a category
4. **Category Existence**: Category must exist before creating product
5. **Deletion Rule**: Deleting product deletes all SKUs (cascade)
6. **Soft Delete**: Deleted products are marked, not removed

### 5.3 SKU Domain Rules

1. **SKU Code Uniqueness**: SKU code must be globally unique
2. **SKU Code Required**: Cannot create SKU without code
3. **Product Required**: SKU must belong to a product
4. **Product Existence**: Product must exist before creating SKU
5. **Price Validation**: Price must be > 0
6. **Stock Validation**: Stock quantity must be >= 0
7. **Reorder Level**: Reorder level must be >= 0
8. **Soft Delete**: Deleted SKUs are marked, not removed

---

## 6. Value Objects (Optional but Recommended)

### 6.1 Price Value Object

```python
class Price:
    amount: Decimal
    
    def __init__(self, amount: Decimal):
        if amount <= 0:
            raise ValueError("Price must be greater than 0")
        if amount.as_tuple().exponent < -2:
            raise ValueError("Price cannot have more than 2 decimal places")
        self.amount = amount
```

**Rationale**:
- ✅ **Encapsulation**: Price validation in one place
- ✅ **Type Safety**: Cannot create invalid price
- ✅ **Reusability**: Use across domain

### 6.2 Quantity Value Object

```python
class Quantity:
    value: int
    
    def __init__(self, value: int):
        if value < 0:
            raise ValueError("Quantity cannot be negative")
        self.value = value
```

**Rationale**:
- ✅ **Encapsulation**: Quantity validation in one place
- ✅ **Type Safety**: Cannot create invalid quantity

**Note**: For MVP, we can use primitives. Value objects add complexity but improve domain modeling.

---

## 7. Domain Exceptions

### 7.1 Exception Hierarchy

```python
class DomainException(Exception):
    """Base exception for domain errors"""
    pass

class CategoryNotFoundException(DomainException):
    """Category not found"""
    pass

class ProductNotFoundException(DomainException):
    """Product not found"""
    pass

class SKUNotFoundException(DomainException):
    """SKU not found"""
    pass

class DuplicateCategoryNameException(DomainException):
    """Category name already exists"""
    pass

class DuplicateProductNameException(DomainException):
    """Product name already exists in category"""
    pass

class DuplicateSKUCodeException(DomainException):
    """SKU code already exists"""
    pass

class CategoryHasProductsException(DomainException):
    """Cannot delete category with products"""
    pass

class InvalidPriceException(DomainException):
    """Invalid price value"""
    pass

class InvalidStockQuantityException(DomainException):
    """Invalid stock quantity"""
    pass
```

**Rationale**:
- ✅ **Specific Exceptions**: Each business rule violation has its own exception
- ✅ **Error Handling**: API layer can map to appropriate HTTP status codes
- ✅ **Debugging**: Clear error messages for developers

---

## 8. Database Schema Summary

### 8.1 Tables

```sql
-- Categories
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

-- Products
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category_id UUID NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,
    UNIQUE(category_id, name)  -- Product name unique within category
);

-- SKUs
CREATE TABLE skus (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku_code VARCHAR(100) NOT NULL UNIQUE,
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    size VARCHAR(50),
    color VARCHAR(50),
    price DECIMAL(10, 2) NOT NULL CHECK (price > 0),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    reorder_level INTEGER DEFAULT 0 CHECK (reorder_level >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);
```

### 8.2 Indexes

```sql
-- Performance indexes
CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_skus_product_id ON skus(product_id);
CREATE INDEX idx_skus_sku_code ON skus(sku_code);

-- Soft delete indexes (for filtering active records)
CREATE INDEX idx_categories_deleted_at ON categories(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_products_deleted_at ON products(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_skus_deleted_at ON skus(deleted_at) WHERE deleted_at IS NULL;
```

**Rationale for Indexes**:
- ✅ **Foreign Keys**: Indexed for fast joins
- ✅ **Unique Lookups**: SKU code indexed for fast searches
- ✅ **Soft Delete**: Partial indexes for filtering active records (PostgreSQL feature)

---

## 9. Design Principles Applied

### 9.1 Domain-Driven Design (DDD)

- ✅ **Entities**: Category, Product, SKU are domain entities
- ✅ **Value Objects**: Price, Quantity (optional)
- ✅ **Domain Exceptions**: Business rule violations
- ✅ **Repository Pattern**: Abstract data access

### 9.2 Clean Architecture

- ✅ **Domain Layer**: Pure business logic, no dependencies
- ✅ **Separation**: Domain models separate from database models
- ✅ **Dependency Inversion**: Domain defines interfaces, infrastructure implements

### 9.3 Production-Grade Practices

- ✅ **UUIDs**: Security and scalability
- ✅ **Soft Deletes**: Audit trail
- ✅ **Timestamps**: Audit information
- ✅ **Constraints**: Database-level validation
- ✅ **Indexes**: Performance optimization
- ✅ **Type Safety**: Strong typing with validation

---

## 10. Trade-offs & Future Considerations

### 10.1 Current Design Trade-offs

| Decision | Pros | Cons | Future Consideration |
|----------|------|------|---------------------|
| **UUIDs** | Security, scalability | Larger storage | Keep for production |
| **Soft Delete** | Audit trail | More complex queries | Keep, add filtering helpers |
| **Price in SKU** | Simple, fast | No price history | Add price_history table if needed |
| **Size/Color as columns** | Simple, flexible | Not normalized | Can refactor to variant table |
| **CASCADE on Product→SKU** | Data consistency | Cannot recover SKUs | Soft delete mitigates this |

### 10.2 Future Enhancements (Out of Scope for MVP)

1. **Price History**: Track price changes over time
2. **Variant Table**: Normalize size/color into separate table
3. **Hierarchical Categories**: Parent-child category relationships
4. **Product Images**: Add image URLs to products
5. **Stock Movements**: Track stock changes (in/out transactions)
6. **Low Stock Alerts**: Automated notifications when stock <= reorder_level
7. **Bulk Operations**: Batch create/update endpoints

---

## 11. Summary

### Key Design Decisions

1. ✅ **UUIDs**: Security and scalability
2. ✅ **Soft Deletes**: Audit trail and recovery
3. ✅ **Decimal for Price**: Financial accuracy
4. ✅ **Integer for Stock**: Whole units only
5. ✅ **Global SKU Uniqueness**: Prevents confusion
6. ✅ **Product Name Unique in Category**: Business rule
7. ✅ **CASCADE Product→SKU**: Logical dependency
8. ✅ **RESTRICT Category→Product**: Data protection

### Validation Layers

1. **Database**: Constraints, foreign keys, check constraints
2. **Domain**: Business rule validation in entities
3. **API**: Pydantic validation for request/response

### Next Steps

1. Implement domain entities in Python
2. Create SQLAlchemy models
3. Set up database migrations (Alembic)
4. Implement repository interfaces
5. Build API layer with FastAPI

---

**Document Version**: 1.0  
**Status**: Ready for Implementation  
**Last Updated**: 2024-01-15

