# Search, Filtering, and Pagination Implementation Design

## Overview

This document details the implementation approach for:
1. **Searching** products and SKUs
2. **Filtering** by category
3. **Pagination** for list endpoints

We'll cover database query strategies, SQLAlchemy patterns, performance optimizations, and edge cases.

---

## 1. Product Search Implementation

### 1.1 Search Requirements

**Endpoint**: `GET /api/v1/products?search=iPhone`

**Requirements**:
- Case-insensitive partial match on product name
- Search across product names only (not descriptions)
- Combine with category filter and pagination
- Handle special characters safely
- Performance: Should work efficiently with large datasets

### 1.2 Database Query Strategy

#### **Option A: ILIKE (PostgreSQL) - Recommended**

```python
# SQLAlchemy query
query = session.query(Product).filter(
    Product.deleted_at.is_(None),
    Product.name.ilike(f"%{search_term}%")
)
```

**SQL Generated**:
```sql
SELECT * FROM products 
WHERE deleted_at IS NULL 
  AND name ILIKE '%iPhone%';
```

**Pros**:
- ✅ Case-insensitive (ILIKE handles this)
- ✅ Partial match (wildcards on both sides)
- ✅ Simple and readable
- ✅ Works well for small to medium datasets (< 100k products)

**Cons**:
- ❌ Cannot use index efficiently (leading wildcard prevents index usage)
- ❌ Slower on very large datasets
- ❌ Full table scan for each search

**Performance**: Good for < 100k products, acceptable for < 1M products

---

#### **Option B: Full-Text Search (PostgreSQL) - For Scale**

```python
# Add full-text search column
from sqlalchemy import func

# Create GIN index on search vector
# ALTER TABLE products ADD COLUMN search_vector tsvector;
# CREATE INDEX idx_products_search ON products USING GIN(search_vector);

query = session.query(Product).filter(
    Product.deleted_at.is_(None),
    func.to_tsvector('english', Product.name).match(search_term)
)
```

**SQL Generated**:
```sql
SELECT * FROM products 
WHERE deleted_at IS NULL 
  AND to_tsvector('english', name) @@ plainto_tsquery('english', 'iPhone');
```

**Pros**:
- ✅ Very fast with GIN index
- ✅ Handles word boundaries intelligently
- ✅ Scales to millions of records
- ✅ Can search multiple columns

**Cons**:
- ❌ More complex setup
- ❌ Requires additional column and index
- ❌ Overkill for small datasets
- ❌ Different matching behavior (word-based, not substring)

**Performance**: Excellent for large datasets (1M+ products)

---

#### **Option C: Trigram Index (PostgreSQL) - Best Balance**

```python
# Enable pg_trgm extension
# CREATE EXTENSION IF NOT EXISTS pg_trgm;
# CREATE INDEX idx_products_name_trgm ON products USING GIN(name gin_trgm_ops);

from sqlalchemy import func

query = session.query(Product).filter(
    Product.deleted_at.is_(None),
    func.similarity(Product.name, search_term) > 0.3
)
# OR for substring matching:
query = session.query(Product).filter(
    Product.deleted_at.is_(None),
    Product.name.ilike(f"%{search_term}%")
)  # This will use the trigram index!
```

**Pros**:
- ✅ Fast with trigram index (even with leading wildcard)
- ✅ Supports fuzzy matching (typos)
- ✅ Good balance of performance and simplicity
- ✅ Works with ILIKE queries

**Cons**:
- ❌ Requires pg_trgm extension
- ❌ Slightly more complex than ILIKE
- ❌ Index size is larger

**Performance**: Excellent for medium to large datasets (100k - 10M products)

---

### 1.3 Recommended Approach

**For MVP/Production**: **Option A (ILIKE)** with proper indexing

**Rationale**:
- Simple to implement
- Good enough for most e-commerce inventory systems
- Can upgrade to Option C (trigram) later if needed
- Most inventory systems have < 100k products

**Implementation**:

```python
# src/infrastructure/persistence/product_repository.py

from sqlalchemy import or_, func
from sqlalchemy.orm import Session

class ProductRepository:
    def __init__(self, session: Session):
        self.session = session
    
    async def find_all(
        self,
        category_id: Optional[UUID] = None,
        search: Optional[str] = None,
        include_deleted: bool = False,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[list[Product], int]:
        query = self.session.query(Product)
        
        # Soft delete filter
        if not include_deleted:
            query = query.filter(Product.deleted_at.is_(None))
        
        # Category filter
        if category_id:
            query = query.filter(Product.category_id == category_id)
        
        # Search filter (case-insensitive partial match)
        if search:
            search_term = search.strip()
            if search_term:
                # Escape special characters for ILIKE
                # PostgreSQL handles this, but be careful with user input
                query = query.filter(
                    Product.name.ilike(f"%{search_term}%")
                )
        
        # Get total count (before pagination)
        total_count = query.count()
        
        # Pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        # Order by name (consistent ordering)
        query = query.order_by(Product.name.asc())
        
        products = query.all()
        
        return products, total_count
```

**SQL Generated**:
```sql
-- Count query
SELECT COUNT(*) FROM products 
WHERE deleted_at IS NULL 
  AND category_id = '550e8400-e29b-41d4-a716-446655440000'
  AND name ILIKE '%iPhone%';

-- Data query
SELECT * FROM products 
WHERE deleted_at IS NULL 
  AND category_id = '550e8400-e29b-41d4-a716-446655440000'
  AND name ILIKE '%iPhone%'
ORDER BY name ASC
LIMIT 20 OFFSET 0;
```

---

### 1.4 Search Input Sanitization

**Security Considerations**:

```python
def sanitize_search_term(search: str) -> str:
    """
    Sanitize search term to prevent SQL injection.
    Since we're using SQLAlchemy parameterized queries, 
    this is mainly for input validation.
    """
    # Trim whitespace
    search = search.strip()
    
    # Remove excessive wildcards (user shouldn't provide these)
    search = search.replace('%', '').replace('_', '')
    
    # Limit length (prevent DoS)
    if len(search) > 100:
        raise ValueError("Search term too long (max 100 characters)")
    
    return search
```

**Note**: SQLAlchemy uses parameterized queries, so SQL injection is prevented. The sanitization is for:
- Input validation
- Preventing excessive wildcards
- Length limits

---

### 1.5 Search Performance Optimization

#### **Indexes**

```sql
-- Index for category filter
CREATE INDEX idx_products_category_id ON products(category_id) 
WHERE deleted_at IS NULL;

-- Index for name search (partial index for active products)
CREATE INDEX idx_products_name ON products(name) 
WHERE deleted_at IS NULL;

-- Composite index for category + name (if filtering by category is common)
CREATE INDEX idx_products_category_name ON products(category_id, name) 
WHERE deleted_at IS NULL;
```

**Why Partial Indexes**:
- Only index active (non-deleted) products
- Smaller index size
- Faster queries
- PostgreSQL feature

#### **Query Optimization**

```python
# Use select_related for category (avoid N+1 queries)
from sqlalchemy.orm import joinedload

query = query.options(
    joinedload(Product.category)  # Eager load category
)
```

**Prevents N+1 Problem**:
- Without: 1 query for products + N queries for categories
- With: 1 query with JOIN

---

## 2. SKU Search Implementation

### 2.1 SKU Search Requirements

**Endpoint**: `GET /api/v1/products/{product_id}/skus?search=128GB`

**Requirements**:
- Search by SKU code (primary)
- Optional: Search by size, color
- Case-insensitive partial match
- Only for SKUs of a specific product

### 2.2 Implementation

```python
class SKURepository:
    def find_by_product(
        self,
        product_id: UUID,
        search: Optional[str] = None,
        include_deleted: bool = False
    ) -> list[SKU]:
        query = self.session.query(SKU).filter(
            SKU.product_id == product_id
        )
        
        # Soft delete filter
        if not include_deleted:
            query = query.filter(SKU.deleted_at.is_(None))
        
        # Search filter (SKU code, size, or color)
        if search:
            search_term = search.strip()
            if search_term:
                query = query.filter(
                    or_(
                        SKU.sku_code.ilike(f"%{search_term}%"),
                        SKU.size.ilike(f"%{search_term}%"),
                        SKU.color.ilike(f"%{search_term}%")
                    )
                )
        
        query = query.order_by(SKU.sku_code.asc())
        
        return query.all()
```

**SQL Generated**:
```sql
SELECT * FROM skus 
WHERE product_id = '770e8400-e29b-41d4-a716-446655440000'
  AND deleted_at IS NULL
  AND (
    sku_code ILIKE '%128GB%' 
    OR size ILIKE '%128GB%' 
    OR color ILIKE '%128GB%'
  )
ORDER BY sku_code ASC;
```

**Indexes**:
```sql
-- Index for product_id (foreign key, already indexed)
-- Index for SKU code search
CREATE INDEX idx_skus_sku_code ON skus(sku_code) 
WHERE deleted_at IS NULL;
```

---

## 3. Category Filtering Implementation

### 3.1 Filter Requirements

**Endpoint**: `GET /api/v1/products?category_id=550e8400-e29b-41d4-a716-446655440000`

**Requirements**:
- Filter products by category ID
- Combine with search and pagination
- Validate category exists (optional, for better error messages)

### 3.2 Implementation

```python
async def find_all(
    self,
    category_id: Optional[UUID] = None,
    search: Optional[str] = None,
    include_deleted: bool = False,
    page: int = 1,
    page_size: int = 20
) -> tuple[list[Product], int]:
    query = self.session.query(Product)
    
    # Soft delete filter
    if not include_deleted:
        query = query.filter(Product.deleted_at.is_(None))
    
    # Category filter
    if category_id:
        # Optional: Validate category exists
        category = await self.session.get(Category, category_id)
        if not category or category.deleted_at:
            raise CategoryNotFoundException(category_id)
        
        query = query.filter(Product.category_id == category_id)
    
    # Search filter
    if search:
        search_term = search.strip()
        if search_term:
            query = query.filter(
                Product.name.ilike(f"%{search_term}%")
            )
    
    # Get total count
    total_count = query.count()
    
    # Pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    # Ordering
    query = query.order_by(Product.name.asc())
    
    # Eager load category (avoid N+1)
    query = query.options(joinedload(Product.category))
    
    products = query.all()
    
    return products, total_count
```

**Performance**:
- Foreign key index on `category_id` makes filtering fast
- Partial index on `(category_id, name)` if filtering is common

---

## 4. Pagination Implementation

### 4.1 Pagination Requirements

**Query Parameters**:
- `page` (integer, default: 1, min: 1)
- `page_size` (integer, default: 20, min: 1, max: 100)

**Response Format**:
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 150,
    "total_pages": 8,
    "has_next": true,
    "has_previous": false
  }
}
```

### 4.2 Implementation Strategy

#### **Option A: OFFSET/LIMIT (Recommended for MVP)**

```python
def paginate(
    query: Query,
    page: int = 1,
    page_size: int = 20
) -> tuple[Query, int, dict]:
    """
    Apply pagination to query and return pagination metadata.
    """
    # Validate inputs
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    if page_size > 100:
        page_size = 100
    
    # Get total count (before pagination)
    total_count = query.count()
    
    # Calculate pagination
    total_pages = math.ceil(total_count / page_size) if total_count > 0 else 0
    offset = (page - 1) * page_size
    
    # Apply pagination
    paginated_query = query.offset(offset).limit(page_size)
    
    # Build pagination metadata
    pagination = {
        "page": page,
        "page_size": page_size,
        "total_items": total_count,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1
    }
    
    return paginated_query, total_count, pagination
```

**SQL Generated**:
```sql
-- Count query
SELECT COUNT(*) FROM products WHERE ...;

-- Data query
SELECT * FROM products WHERE ...
ORDER BY name ASC
LIMIT 20 OFFSET 0;
```

**Pros**:
- ✅ Simple to implement
- ✅ Works with any ordering
- ✅ Easy to understand
- ✅ Good for small to medium datasets

**Cons**:
- ❌ Slow for large offsets (OFFSET 10000 is slow)
- ❌ Count query can be expensive
- ❌ Not suitable for real-time data (count may change)

**Performance**: Good for < 10k pages, acceptable for < 100k pages

---

#### **Option B: Cursor-Based Pagination (For Scale)**

```python
def paginate_cursor(
    query: Query,
    cursor: Optional[str] = None,
    page_size: int = 20
) -> tuple[Query, dict]:
    """
    Cursor-based pagination using last item's ID as cursor.
    """
    if cursor:
        # Decode cursor (base64 encoded ID)
        last_id = decode_cursor(cursor)
        query = query.filter(Product.id > last_id)
    
    query = query.limit(page_size + 1)  # Fetch one extra to check has_next
    results = query.all()
    
    has_next = len(results) > page_size
    if has_next:
        results = results[:-1]  # Remove extra item
    
    next_cursor = encode_cursor(results[-1].id) if results and has_next else None
    
    pagination = {
        "page_size": page_size,
        "has_next": has_next,
        "next_cursor": next_cursor
    }
    
    return results, pagination
```

**Pros**:
- ✅ Very fast (no OFFSET, no COUNT)
- ✅ Consistent results (no duplicates if data changes)
- ✅ Scales to millions of records

**Cons**:
- ❌ No "jump to page N"
- ❌ Requires ordered results (by ID or timestamp)
- ❌ More complex implementation
- ❌ No total count

**Performance**: Excellent for large datasets, real-time data

---

### 4.3 Recommended Approach

**For MVP/Production**: **Option A (OFFSET/LIMIT)**

**Rationale**:
- Simpler to implement and understand
- Good enough for most inventory systems
- Users expect "page 1, 2, 3..." navigation
- Can upgrade to cursor-based later if needed

**Optimization**:
- Cache count queries for short periods (if acceptable)
- Use approximate counts for very large datasets
- Limit max page_size to prevent abuse

---

### 4.4 Pagination Implementation

```python
# src/application/services/product_service.py

from math import ceil
from typing import Optional
from uuid import UUID

class ProductService:
    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo
    
    async def list_products(
        self,
        category_id: Optional[UUID] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
        include_deleted: bool = False
    ) -> dict:
        # Validate pagination parameters
        page = max(1, page)
        page_size = max(1, min(100, page_size))  # Clamp between 1 and 100
        
        # Get products and total count
        products, total_count = await self.product_repo.find_all(
            category_id=category_id,
            search=search,
            include_deleted=include_deleted,
            page=page,
            page_size=page_size
        )
        
        # Calculate pagination metadata
        total_pages = ceil(total_count / page_size) if total_count > 0 else 0
        
        pagination = {
            "page": page,
            "page_size": page_size,
            "total_items": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_previous": page > 1
        }
        
        return {
            "data": [self._to_dto(p) for p in products],
            "pagination": pagination
        }
```

---

## 5. Combined Query Implementation

### 5.1 Complete Example

```python
# src/infrastructure/persistence/product_repository.py

from sqlalchemy import or_, and_
from sqlalchemy.orm import Session, joinedload
from typing import Optional, Tuple
from uuid import UUID
from math import ceil

class ProductRepository:
    def __init__(self, session: Session):
        self.session = session
    
    async def find_all(
        self,
        category_id: Optional[UUID] = None,
        search: Optional[str] = None,
        include_deleted: bool = False,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[list[Product], int]:
        """
        Find all products with filtering, search, and pagination.
        
        Returns:
            Tuple of (products list, total count)
        """
        # Start with base query
        query = self.session.query(Product)
        
        # Build filters
        filters = []
        
        # Soft delete filter
        if not include_deleted:
            filters.append(Product.deleted_at.is_(None))
        
        # Category filter
        if category_id:
            filters.append(Product.category_id == category_id)
        
        # Search filter
        if search:
            search_term = search.strip()
            if search_term:
                # Sanitize search term (remove SQL wildcards from user input)
                search_term = search_term.replace('%', '').replace('_', '')
                filters.append(Product.name.ilike(f"%{search_term}%"))
        
        # Apply all filters
        if filters:
            query = query.filter(and_(*filters))
        
        # Get total count (before pagination, after filters)
        total_count = query.count()
        
        # Pagination
        page = max(1, page)
        page_size = max(1, min(100, page_size))
        offset = (page - 1) * page_size
        
        query = query.offset(offset).limit(page_size)
        
        # Ordering (consistent results)
        query = query.order_by(Product.name.asc(), Product.id.asc())
        
        # Eager load category to avoid N+1 queries
        query = query.options(joinedload(Product.category))
        
        # Execute query
        products = query.all()
        
        return products, total_count
```

### 5.2 Query Execution Flow

```
1. Start with base query (Product table)
   ↓
2. Apply soft delete filter (if not include_deleted)
   ↓
3. Apply category filter (if category_id provided)
   ↓
4. Apply search filter (if search term provided)
   ↓
5. Count total results (for pagination metadata)
   ↓
6. Apply pagination (OFFSET + LIMIT)
   ↓
7. Apply ordering (name ASC, id ASC for consistency)
   ↓
8. Eager load category (JOIN to avoid N+1)
   ↓
9. Execute query and return results
```

---

## 6. Performance Optimizations

### 6.1 Database Indexes

```sql
-- Products table indexes

-- 1. Category filter index (most common filter)
CREATE INDEX idx_products_category_id ON products(category_id) 
WHERE deleted_at IS NULL;

-- 2. Name search index (for ILIKE queries)
-- Note: ILIKE with leading wildcard won't use this efficiently,
-- but it helps with ordering
CREATE INDEX idx_products_name ON products(name) 
WHERE deleted_at IS NULL;

-- 3. Composite index for category + name (if filtering by category is common)
CREATE INDEX idx_products_category_name ON products(category_id, name) 
WHERE deleted_at IS NULL;

-- 4. Soft delete filter (partial index)
CREATE INDEX idx_products_deleted_at ON products(deleted_at) 
WHERE deleted_at IS NULL;
```

### 6.2 Query Optimization

```python
# Use select_related/joinedload to avoid N+1 queries
query = query.options(
    joinedload(Product.category)  # Eager load category
)

# Use select() to only fetch needed columns (if not loading full objects)
# query = query.with_entities(Product.id, Product.name, ...)
```

### 6.3 Caching Strategy (Optional)

```python
# Cache count queries for short periods (if acceptable)
from functools import lru_cache
import hashlib

def get_cache_key(category_id, search, include_deleted):
    """Generate cache key for query"""
    key = f"{category_id}:{search}:{include_deleted}"
    return hashlib.md5(key.encode()).hexdigest()

# Cache for 30 seconds
@lru_cache(maxsize=100)
def cached_count(cache_key: str, ttl: int = 30):
    # Implementation with TTL
    pass
```

**Trade-off**: Cached counts may be slightly stale, but much faster.

---

## 7. Edge Cases & Error Handling

### 7.1 Edge Cases

#### **Empty Search Term**
```python
if search:
    search_term = search.strip()
    if not search_term:  # Empty after trim
        # Don't apply search filter
        pass
    else:
        query = query.filter(Product.name.ilike(f"%{search_term}%"))
```

#### **Invalid Page Number**
```python
page = max(1, page)  # Clamp to minimum 1
```

#### **Invalid Page Size**
```python
page_size = max(1, min(100, page_size))  # Clamp between 1 and 100
```

#### **Page Beyond Total**
```python
if page > total_pages and total_pages > 0:
    # Return empty results or error
    return [], 0, {"error": "Page number exceeds total pages"}
```

#### **Special Characters in Search**
```python
# Remove SQL wildcards from user input (we add them ourselves)
search_term = search_term.replace('%', '').replace('_', '')
```

#### **Very Long Search Terms**
```python
if len(search_term) > 100:
    raise ValueError("Search term too long (max 100 characters)")
```

### 7.2 Error Handling

```python
# src/api/v1/schemas/product.py

from pydantic import BaseModel, Field, validator

class ProductListQueryParams(BaseModel):
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    category_id: Optional[UUID] = Field(default=None, description="Filter by category")
    search: Optional[str] = Field(default=None, max_length=100, description="Search term")
    include_deleted: bool = Field(default=False, description="Include deleted items")
    
    @validator('search')
    def validate_search(cls, v):
        if v:
            v = v.strip()
            if len(v) > 100:
                raise ValueError("Search term too long (max 100 characters)")
        return v if v else None
```

---

## 8. Testing Strategy

### 8.1 Unit Tests

```python
# tests/unit/test_product_repository.py

async def test_find_all_with_search():
    # Test search functionality
    products, count = await repo.find_all(search="iPhone")
    assert all("iPhone" in p.name for p in products)

async def test_find_all_with_category_filter():
    # Test category filtering
    products, count = await repo.find_all(category_id=category.id)
    assert all(p.category_id == category.id for p in products)

async def test_find_all_with_pagination():
    # Test pagination
    products, count = await repo.find_all(page=1, page_size=10)
    assert len(products) <= 10
    assert count >= len(products)
```

### 8.2 Integration Tests

```python
# tests/integration/test_product_api.py

async def test_list_products_with_search_and_filter():
    # Create test data
    category = await create_category("Electronics")
    product1 = await create_product("iPhone 15", category.id)
    product2 = await create_product("Samsung Galaxy", category.id)
    
    # Test search
    response = await client.get("/api/v1/products?search=iPhone")
    assert response.status_code == 200
    assert len(response.json()["data"]) == 1
    
    # Test filter
    response = await client.get(f"/api/v1/products?category_id={category.id}")
    assert response.status_code == 200
    assert len(response.json()["data"]) == 2
    
    # Test combined
    response = await client.get(
        f"/api/v1/products?category_id={category.id}&search=iPhone&page=1&page_size=10"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) == 1
    assert data["pagination"]["total_items"] == 1
```

---

## 9. Summary & Recommendations

### 9.1 Implementation Summary

| Feature | Approach | Performance | Complexity |
|---------|----------|-------------|------------|
| **Search** | ILIKE with wildcards | Good (< 100k products) | Low |
| **Filter** | WHERE clause on category_id | Excellent (indexed) | Low |
| **Pagination** | OFFSET/LIMIT | Good (< 10k pages) | Low |

### 9.2 Recommended Implementation

1. **Search**: Use `ILIKE` with proper indexing
2. **Filter**: Use `WHERE category_id = ?` with foreign key index
3. **Pagination**: Use `OFFSET/LIMIT` with count query
4. **Optimization**: Eager load related data (category) to avoid N+1
5. **Indexes**: Create partial indexes on filtered columns

### 9.3 Future Enhancements

If performance becomes an issue:

1. **Search**: Upgrade to trigram indexes (pg_trgm extension)
2. **Pagination**: Switch to cursor-based pagination
3. **Caching**: Add Redis cache for count queries
4. **Full-Text Search**: Use PostgreSQL full-text search for advanced search

---

## 10. Code Example: Complete Implementation

```python
# src/infrastructure/persistence/product_repository.py

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from typing import Optional, Tuple
from uuid import UUID

class ProductRepository:
    def __init__(self, session: Session):
        self.session = session
    
    async def find_all(
        self,
        category_id: Optional[UUID] = None,
        search: Optional[str] = None,
        include_deleted: bool = False,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[list[Product], int]:
        """
        Find products with filtering, search, and pagination.
        
        Args:
            category_id: Filter by category (optional)
            search: Search term for product name (optional)
            include_deleted: Include soft-deleted products (default: False)
            page: Page number (default: 1)
            page_size: Items per page (default: 20, max: 100)
        
        Returns:
            Tuple of (products list, total count)
        """
        # Start query
        query = self.session.query(Product)
        
        # Build filters
        filters = []
        
        # Soft delete filter
        if not include_deleted:
            filters.append(Product.deleted_at.is_(None))
        
        # Category filter
        if category_id:
            filters.append(Product.category_id == category_id)
        
        # Search filter
        if search:
            search_term = search.strip()
            if search_term:
                # Sanitize: remove SQL wildcards (we add them)
                search_term = search_term.replace('%', '').replace('_', '')
                # Limit length
                if len(search_term) > 100:
                    search_term = search_term[:100]
                filters.append(Product.name.ilike(f"%{search_term}%"))
        
        # Apply filters
        if filters:
            query = query.filter(and_(*filters))
        
        # Get total count (before pagination)
        total_count = query.count()
        
        # Pagination
        page = max(1, page)
        page_size = max(1, min(100, page_size))
        offset = (page - 1) * page_size
        
        query = query.offset(offset).limit(page_size)
        
        # Ordering (consistent results)
        query = query.order_by(Product.name.asc(), Product.id.asc())
        
        # Eager load category (avoid N+1)
        query = query.options(joinedload(Product.category))
        
        # Execute
        products = query.all()
        
        return products, total_count
```

---

**Document Version**: 1.0  
**Status**: Ready for Implementation  
**Last Updated**: 2024-01-15

