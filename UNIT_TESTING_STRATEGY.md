# Unit Testing Strategy - Inventory Management Service

## Overview

This document defines the unit testing strategy for Category, Product, and SKU modules. Unit tests focus on testing individual components in isolation, with mocked dependencies.

**Testing Philosophy**:
- Test business logic thoroughly
- Test edge cases and error conditions
- Keep tests fast and independent
- Use mocks for external dependencies
- Aim for high code coverage (>80%)

---

## Testing Layers

### 1. Domain Layer Tests
**Purpose**: Test business logic and validation in entities

**Dependencies**: None (pure Python classes)

**Mocking**: Not needed (no external dependencies)

### 2. Application Layer Tests (Services)
**Purpose**: Test business logic orchestration and use cases

**Dependencies**: Repository interfaces

**Mocking**: Mock repository interfaces

### 3. Infrastructure Layer Tests (Repositories)
**Purpose**: Test data access logic and queries

**Dependencies**: Database (use test database or in-memory)

**Mocking**: Use test database, not mocks

### 4. API Layer Tests (Controllers)
**Purpose**: Test request/response handling

**Dependencies**: Services

**Mocking**: Mock services

---

## 1. Category Module Testing Strategy

### 1.1 Domain Entity Tests (`test_category.py`)

#### **Test: Category.create() - Valid Input**
**What**: Test creating a category with valid name and description
**Why**: Ensures the factory method correctly creates entities with proper validation
**Test Cases**:
- Valid name and description
- Valid name, no description
- Valid name, empty description (should become None)

**Why Important**: 
- Factory method is the primary way to create categories
- Validates business rules are enforced
- Ensures timestamps are set correctly

---

#### **Test: Category.create() - Invalid Name**
**What**: Test validation errors for invalid names
**Why**: Prevents invalid data from entering the system
**Test Cases**:
- Empty name (raises ValueError)
- Whitespace-only name (raises ValueError)
- Name exceeding 255 characters (raises ValueError)
- None name (raises ValueError)

**Why Important**:
- **Data Integrity**: Prevents invalid categories from being created
- **Business Rules**: Enforces name requirements at domain level
- **Early Validation**: Catches errors before database operations

---

#### **Test: Category.create() - Invalid Description**
**What**: Test validation errors for invalid descriptions
**Why**: Ensures description constraints are enforced
**Test Cases**:
- Description exceeding 1000 characters (raises ValueError)
- Valid description (no error)

**Why Important**:
- **Database Constraints**: Prevents database errors
- **Data Quality**: Ensures reasonable description lengths

---

#### **Test: Category.update() - Valid Updates**
**What**: Test updating category name and description
**Why**: Ensures update logic works correctly
**Test Cases**:
- Update name only
- Update description only
- Update both name and description
- Update with None description (clears description)
- Verify updated_at timestamp changes

**Why Important**:
- **Business Logic**: Update is a core operation
- **Audit Trail**: Ensures timestamps are updated correctly
- **Data Consistency**: Verifies updates don't corrupt data

---

#### **Test: Category.update() - Invalid Updates**
**What**: Test validation errors during updates
**Why**: Prevents invalid updates
**Test Cases**:
- Empty name (raises ValueError)
- Name exceeding 255 characters (raises ValueError)
- Description exceeding 1000 characters (raises ValueError)

**Why Important**:
- **Consistency**: Same validation rules apply to create and update
- **Data Integrity**: Prevents invalid updates

---

#### **Test: Category.soft_delete() and restore()**
**What**: Test soft delete and restore functionality
**Why**: Ensures soft delete works correctly
**Test Cases**:
- Soft delete sets deleted_at timestamp
- Soft delete updates updated_at timestamp
- Restore clears deleted_at
- Restore updates updated_at
- Multiple soft deletes (idempotent)

**Why Important**:
- **Data Recovery**: Soft delete allows data recovery
- **Audit Trail**: Preserves historical data
- **Business Logic**: Core functionality for data management

---

#### **Test: Category Equality and Hashing**
**What**: Test __eq__ and __hash__ methods
**Why**: Ensures categories can be used in sets and compared
**Test Cases**:
- Two categories with same ID are equal
- Two categories with different IDs are not equal
- Category equals itself
- Hash is consistent

**Why Important**:
- **Data Structures**: Allows using categories in sets/dicts
- **Comparisons**: Enables efficient lookups
- **Python Conventions**: Follows Python best practices

---

### 1.2 Category Service Tests (`test_category_service.py`)

#### **Test: create_category() - Success**
**What**: Test successful category creation
**Why**: Core business operation
**Test Cases**:
- Create category with valid name and description
- Repository.create() is called with correct entity
- Returns created category

**Why Important**:
- **Integration**: Tests service-repository interaction
- **Business Flow**: Verifies complete create flow
- **Orchestration**: Ensures service coordinates correctly

---

#### **Test: create_category() - Duplicate Name**
**What**: Test duplicate name detection
**Why**: Prevents duplicate categories
**Test Cases**:
- Repository.find_by_name() returns existing category
- Raises DuplicateCategoryNameException
- Repository.create() is not called

**Why Important**:
- **Business Rule**: Category names must be unique
- **Data Integrity**: Prevents duplicate categories
- **Error Handling**: Ensures proper exception is raised

---

#### **Test: get_category_by_id() - Success**
**What**: Test retrieving category by ID
**Why**: Core read operation
**Test Cases**:
- Repository.find_by_id() returns category
- Returns category entity
- Include deleted flag is passed correctly

**Why Important**:
- **Data Access**: Verifies retrieval logic
- **Parameter Passing**: Ensures flags are handled correctly

---

#### **Test: get_category_by_id() - Not Found**
**What**: Test category not found scenario
**Why**: Error handling is critical
**Test Cases**:
- Repository.find_by_id() returns None
- Raises CategoryNotFoundException
- Exception includes correct category_id

**Why Important**:
- **Error Handling**: Ensures proper error responses
- **User Experience**: Clear error messages
- **API Layer**: Exception will be mapped to 404

---

#### **Test: list_categories()**
**What**: Test listing all categories
**Why**: Core read operation
**Test Cases**:
- Repository.find_all() returns list
- Returns all categories
- Include deleted flag is passed correctly

**Why Important**:
- **Data Retrieval**: Verifies list operation
- **Filtering**: Ensures soft delete filtering works

---

#### **Test: update_category() - Success**
**What**: Test successful category update
**Why**: Core update operation
**Test Cases**:
- Get existing category
- Check for duplicate name (excluding current)
- Update category entity
- Repository.update() is called
- Returns updated category

**Why Important**:
- **Business Logic**: Update is a complex operation
- **Duplicate Prevention**: Ensures name uniqueness on update
- **Data Consistency**: Verifies update flow

---

#### **Test: update_category() - Not Found**
**What**: Test updating non-existent category
**Why**: Error handling
**Test Cases**:
- get_category_by_id() raises CategoryNotFoundException
- Exception is propagated

**Why Important**:
- **Error Handling**: Prevents updating non-existent categories
- **Data Integrity**: Ensures only existing categories are updated

---

#### **Test: update_category() - Duplicate Name**
**What**: Test duplicate name on update
**Why**: Prevents duplicate names after update
**Test Cases**:
- Name is changed
- exists_by_name() returns True (excluding current category)
- Raises DuplicateCategoryNameException
- Repository.update() is not called

**Why Important**:
- **Business Rule**: Names must remain unique
- **Edge Case**: Handles name change scenario
- **Data Integrity**: Prevents duplicate names

---

#### **Test: delete_category() - Success**
**What**: Test successful category deletion
**Why**: Core delete operation
**Test Cases**:
- Get existing category
- Soft delete is called on entity
- Repository.delete() is called
- No exception raised

**Why Important**:
- **Business Logic**: Delete is a critical operation
- **Soft Delete**: Ensures soft delete is used
- **Data Preservation**: Verifies data is not hard deleted

---

#### **Test: delete_category() - Not Found**
**What**: Test deleting non-existent category
**Why**: Error handling
**Test Cases**:
- get_category_by_id() raises CategoryNotFoundException
- Exception is propagated

**Why Important**:
- **Error Handling**: Prevents deleting non-existent categories
- **Idempotency**: Multiple delete attempts should fail consistently

---

### 1.3 Category Repository Tests (`test_category_repository.py`)

**Note**: Repository tests are integration tests (use test database), but we'll test them as unit tests with mocked database.

#### **Test: create() - Success**
**What**: Test creating category in database
**Why**: Verifies database operations
**Test Cases**:
- Check for duplicate name
- Convert entity to model
- Add to session
- Flush and refresh
- Convert model back to entity
- Returns created category

**Why Important**:
- **Data Persistence**: Ensures data is saved correctly
- **Mapping**: Verifies entity-model conversion
- **Database Operations**: Tests SQLAlchemy integration

---

#### **Test: create() - Duplicate Name**
**What**: Test duplicate name detection
**Why**: Database-level validation
**Test Cases**:
- find_by_name() returns existing category
- Raises DuplicateCategoryNameException
- No database insert occurs

**Why Important**:
- **Data Integrity**: Prevents duplicate at database level
- **Error Handling**: Ensures proper exception

---

#### **Test: find_by_id() - Found**
**What**: Test retrieving category by ID
**Why**: Core query operation
**Test Cases**:
- Query returns model
- Convert model to entity
- Returns category entity
- Include deleted flag works correctly

**Why Important**:
- **Query Logic**: Verifies SQL query construction
- **Mapping**: Tests model-entity conversion
- **Filtering**: Ensures soft delete filtering

---

#### **Test: find_by_id() - Not Found**
**What**: Test category not found
**Why**: Error handling
**Test Cases**:
- Query returns None
- Returns None (not exception)

**Why Important**:
- **Null Handling**: Ensures None is returned (not exception)
- **Service Layer**: Service will raise exception

---

#### **Test: find_all()**
**What**: Test listing all categories
**Why**: Core query operation
**Test Cases**:
- Query returns multiple models
- Convert all to entities
- Returns list of entities
- Include deleted flag works correctly
- Ordering is correct (by name)

**Why Important**:
- **Query Logic**: Verifies list query
- **Ordering**: Ensures consistent results
- **Mapping**: Tests bulk conversion

---

#### **Test: update() - Success**
**What**: Test updating category in database
**Why**: Verifies update operations
**Test Cases**:
- Find existing model
- Update model fields
- Flush and refresh
- Convert to entity
- Returns updated category

**Why Important**:
- **Data Persistence**: Ensures updates are saved
- **Mapping**: Verifies entity-model conversion
- **Database Operations**: Tests update query

---

#### **Test: delete() - Success**
**What**: Test soft deleting category
**Why**: Verifies delete operations
**Test Cases**:
- Find existing model
- Update deleted_at timestamp
- Flush changes
- No exception raised

**Why Important**:
- **Soft Delete**: Ensures soft delete is implemented
- **Data Preservation**: Verifies data is not removed

---

### 1.4 Category Controller Tests (`test_category_controller.py`)

#### **Test: create_category() - Success**
**What**: Test HTTP request handling for create
**Why**: Verifies API layer integration
**Test Cases**:
- Service.create_category() is called with correct parameters
- Returns CategoryResponse DTO
- Response has correct fields

**Why Important**:
- **API Integration**: Tests controller-service interaction
- **DTO Conversion**: Verifies entity-to-DTO conversion
- **HTTP Layer**: Ensures proper request handling

---

#### **Test: create_category() - Service Exception**
**What**: Test error propagation from service
**Why**: Error handling in API layer
**Test Cases**:
- Service raises DuplicateCategoryNameException
- Exception is propagated (not caught)
- Error handler will convert to HTTP response

**Why Important**:
- **Error Propagation**: Ensures errors reach error handler
- **Separation**: Controller doesn't handle business errors

---

#### **Test: get_category() - Success**
**What**: Test retrieving category via HTTP
**Why**: Core read operation
**Test Cases**:
- Service.get_category_by_id() is called
- Returns CategoryResponse DTO
- Include deleted flag is passed correctly

**Why Important**:
- **API Integration**: Tests GET endpoint
- **Parameter Passing**: Ensures query params are handled

---

#### **Test: list_categories() - Success**
**What**: Test listing categories via HTTP
**Why**: Core list operation
**Test Cases**:
- Service.list_categories() is called
- Returns list of CategoryResponse DTOs
- Include deleted flag is passed correctly

**Why Important**:
- **API Integration**: Tests list endpoint
- **DTO Conversion**: Verifies bulk conversion

---

#### **Test: update_category() - Success**
**What**: Test updating category via HTTP
**Why**: Core update operation
**Test Cases**:
- Service.update_category() is called with correct parameters
- Returns CategoryResponse DTO
- All fields are updated

**Why Important**:
- **API Integration**: Tests PUT endpoint
- **Request Handling**: Verifies request body parsing

---

#### **Test: delete_category() - Success**
**What**: Test deleting category via HTTP
**Why**: Core delete operation
**Test Cases**:
- Service.delete_category() is called
- Returns 204 No Content response
- No response body

**Why Important**:
- **API Integration**: Tests DELETE endpoint
- **HTTP Status**: Ensures correct status code
- **RESTful**: Follows REST conventions

---

## 2. Product Module Testing Strategy

### 2.1 Domain Entity Tests (`test_product.py`)

#### **Test: Product.create() - Valid Input**
**What**: Test creating product with valid data
**Why**: Ensures factory method works correctly
**Test Cases**:
- Valid name, category_id, and description
- Valid name and category_id, no description
- Verify timestamps are set

**Why Important**:
- **Factory Method**: Primary way to create products
- **Business Rules**: Enforces validation
- **Data Integrity**: Ensures required fields

---

#### **Test: Product.create() - Invalid Name**
**What**: Test name validation
**Why**: Prevents invalid products
**Test Cases**:
- Empty name (raises ValueError)
- Name exceeding 255 characters (raises ValueError)
- Whitespace-only name (raises ValueError)

**Why Important**:
- **Data Quality**: Ensures valid product names
- **Database Constraints**: Prevents database errors
- **Business Rules**: Enforces name requirements

---

#### **Test: Product.create() - Invalid Category ID**
**What**: Test category_id validation
**Why**: Ensures product belongs to category
**Test Cases**:
- None category_id (raises ValueError)
- Empty UUID (raises ValueError)

**Why Important**:
- **Business Rule**: Product must belong to category
- **Data Integrity**: Prevents orphaned products
- **Relationship**: Ensures foreign key is valid

---

#### **Test: Product.create() - Invalid Description**
**What**: Test description validation
**Why**: Ensures description constraints
**Test Cases**:
- Description exceeding 2000 characters (raises ValueError)
- Valid description (no error)

**Why Important**:
- **Database Constraints**: Prevents database errors
- **Data Quality**: Ensures reasonable description lengths

---

#### **Test: Product.update() - Valid Updates**
**What**: Test updating product
**Why**: Core update operation
**Test Cases**:
- Update name only
- Update category_id
- Update description
- Update all fields
- Verify updated_at changes

**Why Important**:
- **Business Logic**: Update is a core operation
- **Audit Trail**: Ensures timestamps are updated
- **Data Consistency**: Verifies updates work correctly

---

#### **Test: Product.update() - Invalid Updates**
**What**: Test validation errors during update
**Why**: Prevents invalid updates
**Test Cases**:
- Empty name (raises ValueError)
- Invalid category_id (raises ValueError)
- Description too long (raises ValueError)

**Why Important**:
- **Consistency**: Same validation for create and update
- **Data Integrity**: Prevents invalid updates

---

### 2.2 Product Service Tests (`test_product_service.py`)

#### **Test: create_product() - Success**
**What**: Test successful product creation
**Why**: Core business operation
**Test Cases**:
- Category repository validates category exists
- Product repository checks for duplicate name
- Product entity is created
- Repository.create() is called
- Returns created product

**Why Important**:
- **Business Logic**: Complex operation with multiple validations
- **Category Validation**: Ensures product belongs to valid category
- **Orchestration**: Tests service coordination

---

#### **Test: create_product() - Category Not Found**
**What**: Test category validation
**Why**: Prevents orphaned products
**Test Cases**:
- Category repository returns None
- Raises CategoryNotFoundException
- Product repository is not called

**Why Important**:
- **Business Rule**: Product must belong to existing category
- **Data Integrity**: Prevents invalid foreign keys
- **Error Handling**: Ensures proper exception

---

#### **Test: create_product() - Duplicate Name in Category**
**What**: Test duplicate name detection
**Why**: Prevents duplicate products in category
**Test Cases**:
- Product repository finds existing product with same name
- Raises DuplicateProductNameException
- Repository.create() is not called

**Why Important**:
- **Business Rule**: Product names unique within category
- **Data Integrity**: Prevents duplicates
- **Error Handling**: Ensures proper exception

---

#### **Test: list_products() - Success**
**What**: Test listing products with filters
**Why**: Core read operation with complexity
**Test Cases**:
- No filters: returns all products
- With category_id filter: validates category exists
- With search: passes search term to repository
- With pagination: calculates pagination metadata
- Returns products and pagination

**Why Important**:
- **Complex Operation**: Multiple parameters and validations
- **Pagination**: Ensures metadata is calculated correctly
- **Filtering**: Verifies category validation

---

#### **Test: list_products() - Category Not Found**
**What**: Test category validation in list
**Why**: Error handling for filter
**Test Cases**:
- category_id provided but category doesn't exist
- Raises CategoryNotFoundException

**Why Important**:
- **Error Handling**: Prevents filtering by invalid category
- **User Experience**: Clear error message

---

#### **Test: update_product() - Success**
**What**: Test successful product update
**Why**: Core update operation
**Test Cases**:
- Get existing product
- Validate new category exists (if changed)
- Check for duplicate name (excluding current)
- Update product entity
- Repository.update() is called
- Returns updated product

**Why Important**:
- **Complex Operation**: Multiple validations
- **Category Change**: Handles category updates
- **Duplicate Prevention**: Ensures name uniqueness

---

#### **Test: update_product() - Category Not Found**
**What**: Test category validation on update
**Why**: Prevents invalid category updates
**Test Cases**:
- Category_id changed
- New category doesn't exist
- Raises CategoryNotFoundException

**Why Important**:
- **Data Integrity**: Prevents invalid foreign keys
- **Error Handling**: Ensures proper exception

---

### 2.3 Product Repository Tests (`test_product_repository.py`)

#### **Test: find_all() - With Search**
**What**: Test search functionality
**Why**: Core feature for product discovery
**Test Cases**:
- Search term is sanitized (wildcards removed)
- ILIKE query is constructed correctly
- Results are filtered by search term
- Search is case-insensitive

**Why Important**:
- **User Experience**: Search is critical feature
- **Query Logic**: Verifies SQL query construction
- **Security**: Ensures search term is sanitized

---

#### **Test: find_all() - With Category Filter**
**What**: Test category filtering
**Why**: Core filtering feature
**Test Cases**:
- Category filter is applied correctly
- Query includes category_id filter
- Results are filtered correctly

**Why Important**:
- **Filtering**: Core feature for product browsing
- **Query Logic**: Verifies filter application

---

#### **Test: find_all() - With Pagination**
**What**: Test pagination logic
**Why**: Handles large product lists
**Test Cases**:
- Offset is calculated correctly
- Limit is applied correctly
- Count query returns total
- Pagination metadata is accurate

**Why Important**:
- **Performance**: Pagination is essential for large datasets
- **User Experience**: Enables efficient browsing
- **Query Optimization**: Verifies efficient queries

---

#### **Test: find_all() - Combined Filters**
**What**: Test multiple filters together
**Why**: Real-world usage scenario
**Test Cases**:
- Search + category filter + pagination
- All filters are applied correctly
- Results match all criteria

**Why Important**:
- **Real-World**: Users combine filters
- **Query Logic**: Verifies complex query construction
- **Correctness**: Ensures filters work together

---

## 3. SKU Module Testing Strategy

### 3.1 Domain Entity Tests (`test_sku.py`)

#### **Test: SKU.create() - Valid Input**
**What**: Test creating SKU with valid data
**Why**: Ensures factory method works correctly
**Test Cases**:
- Valid sku_code, product_id, price, stock
- Valid with size and color
- Valid with default values
- Verify timestamps are set

**Why Important**:
- **Factory Method**: Primary way to create SKUs
- **Business Rules**: Enforces validation
- **Data Integrity**: Ensures required fields

---

#### **Test: SKU.create() - Invalid SKU Code**
**What**: Test SKU code validation
**Why**: Prevents invalid SKU codes
**Test Cases**:
- Empty code (raises ValueError)
- Code exceeding 100 characters (raises ValueError)
- Whitespace-only code (raises ValueError)

**Why Important**:
- **Business Rule**: SKU code is required and unique
- **Data Quality**: Ensures valid codes
- **Database Constraints**: Prevents database errors

---

#### **Test: SKU.create() - Invalid Price**
**What**: Test price validation
**Why**: Financial accuracy is critical
**Test Cases**:
- Price <= 0 (raises ValueError)
- Price with > 2 decimal places (raises ValueError)
- Valid price (no error)

**Why Important**:
- **Financial Accuracy**: Price must be positive
- **Decimal Precision**: Prevents rounding errors
- **Business Rule**: Critical for inventory management

---

#### **Test: SKU.create() - Invalid Stock Quantity**
**What**: Test stock quantity validation
**Why**: Prevents invalid inventory states
**Test Cases**:
- Negative stock (raises ValueError)
- Zero stock (valid)
- Positive stock (valid)

**Why Important**:
- **Inventory Management**: Stock cannot be negative
- **Business Rule**: Critical for inventory accuracy
- **Data Integrity**: Prevents invalid states

---

#### **Test: SKU.create() - Invalid Reorder Level**
**What**: Test reorder level validation
**Why**: Ensures valid reorder thresholds
**Test Cases**:
- Negative reorder level (raises ValueError)
- Zero reorder level (valid)
- Positive reorder level (valid)

**Why Important**:
- **Business Logic**: Reorder level must be non-negative
- **Inventory Management**: Used for stock alerts

---

#### **Test: SKU.update_stock() - Valid Updates**
**What**: Test stock-only updates
**Why**: Convenience method for frequent updates
**Test Cases**:
- Update to positive value
- Update to zero
- Verify updated_at changes
- Other fields unchanged

**Why Important**:
- **Performance**: Frequent operation needs to be fast
- **Convenience**: Separate method for common operation
- **Data Integrity**: Ensures only stock is updated

---

#### **Test: SKU.update_stock() - Invalid Stock**
**What**: Test stock validation
**Why**: Prevents invalid stock values
**Test Cases**:
- Negative stock (raises ValueError)
- Valid stock (no error)

**Why Important**:
- **Business Rule**: Stock cannot be negative
- **Data Integrity**: Prevents invalid inventory

---

### 3.2 SKU Service Tests (`test_sku_service.py`)

#### **Test: create_sku() - Success**
**What**: Test successful SKU creation
**Why**: Core business operation
**Test Cases**:
- Product repository validates product exists
- SKU repository checks for duplicate code
- SKU entity is created with validation
- Repository.create() is called
- Returns created SKU

**Why Important**:
- **Business Logic**: Complex operation with validations
- **Product Validation**: Ensures SKU belongs to valid product
- **Orchestration**: Tests service coordination

---

#### **Test: create_sku() - Product Not Found**
**What**: Test product validation
**Why**: Prevents orphaned SKUs
**Test Cases**:
- Product repository returns None
- Raises ProductNotFoundException
- SKU repository is not called

**Why Important**:
- **Business Rule**: SKU must belong to existing product
- **Data Integrity**: Prevents invalid foreign keys
- **Error Handling**: Ensures proper exception

---

#### **Test: create_sku() - Duplicate SKU Code**
**What**: Test duplicate code detection
**Why**: Prevents duplicate SKU codes
**Test Cases**:
- SKU repository finds existing SKU with same code
- Raises DuplicateSKUCodeException
- Repository.create() is not called

**Why Important**:
- **Business Rule**: SKU codes must be globally unique
- **Data Integrity**: Prevents duplicates
- **Inventory Management**: Critical for accurate tracking

---

#### **Test: list_skus_by_product() - Success**
**What**: Test listing SKUs for a product
**Why**: Core read operation
**Test Cases**:
- Product repository validates product exists
- SKU repository finds all SKUs for product
- Returns list of SKUs
- Include deleted flag is passed correctly

**Why Important**:
- **Product Validation**: Ensures product exists
- **Data Retrieval**: Verifies list operation
- **Filtering**: Ensures soft delete filtering

---

#### **Test: list_skus_by_product() - Product Not Found**
**What**: Test product validation in list
**Why**: Error handling
**Test Cases**:
- Product doesn't exist
- Raises ProductNotFoundException

**Why Important**:
- **Error Handling**: Prevents listing SKUs for invalid product
- **User Experience**: Clear error message

---

#### **Test: update_sku_stock() - Success**
**What**: Test stock-only updates
**Why**: Convenience method for frequent operations
**Test Cases**:
- Get existing SKU
- Update stock quantity
- Repository.update() is called
- Returns updated SKU

**Why Important**:
- **Performance**: Frequent operation needs to be efficient
- **Convenience**: Separate method for common operation
- **Business Logic**: Verifies stock update flow

---

#### **Test: update_sku() - Duplicate Code**
**What**: Test duplicate code on update
**Why**: Prevents duplicate codes after update
**Test Cases**:
- SKU code is changed
- exists_by_code() returns True (excluding current SKU)
- Raises DuplicateSKUCodeException
- Repository.update() is not called

**Why Important**:
- **Business Rule**: Codes must remain unique
- **Edge Case**: Handles code change scenario
- **Data Integrity**: Prevents duplicate codes

---

## Testing Best Practices

### 1. Test Organization

**Structure**:
```
tests/
├── unit/
│   ├── domain/
│   │   ├── test_category.py
│   │   ├── test_product.py
│   │   └── test_sku.py
│   ├── application/
│   │   ├── test_category_service.py
│   │   ├── test_product_service.py
│   │   └── test_sku_service.py
│   └── api/
│       ├── test_category_controller.py
│       ├── test_product_controller.py
│       └── test_sku_controller.py
```

**Why**:
- **Clarity**: Mirrors source structure
- **Maintainability**: Easy to find tests
- **Scalability**: Easy to add new tests

---

### 2. Test Naming

**Convention**: `test_<method>_<scenario>_<expected_result>`

**Examples**:
- `test_create_category_with_valid_name_returns_category()`
- `test_create_category_with_duplicate_name_raises_exception()`
- `test_update_product_with_invalid_category_raises_exception()`

**Why**:
- **Readability**: Test name describes what it tests
- **Documentation**: Tests serve as documentation
- **Debugging**: Easy to identify failing tests

---

### 3. Test Isolation

**Principles**:
- Each test is independent
- Tests don't share state
- Tests can run in any order
- Tests are idempotent

**Why**:
- **Reliability**: Tests don't affect each other
- **Parallel Execution**: Tests can run in parallel
- **Debugging**: Easier to isolate failures

---

### 4. Mocking Strategy

**Domain Layer**: No mocks (pure Python)

**Service Layer**: Mock repositories
- Use `unittest.mock` or `pytest-mock`
- Mock repository methods
- Verify method calls

**Controller Layer**: Mock services
- Mock service methods
- Verify service calls
- Test DTO conversion

**Why**:
- **Isolation**: Tests individual components
- **Speed**: No database access
- **Focus**: Tests business logic, not infrastructure

---

### 5. Test Coverage Goals

**Target Coverage**:
- Domain Layer: 100% (pure business logic)
- Service Layer: >90% (business orchestration)
- Controller Layer: >80% (request handling)
- Repository Layer: >85% (data access)

**Why**:
- **Confidence**: High coverage ensures reliability
- **Quality**: Catches bugs early
- **Maintainability**: Tests document expected behavior

---

### 6. Test Data

**Fixtures**:
- Use pytest fixtures for test data
- Create factories for entities
- Reuse fixtures across tests

**Why**:
- **DRY**: Don't repeat test data creation
- **Maintainability**: Change data in one place
- **Readability**: Tests focus on logic, not data setup

---

### 7. Assertions

**Principles**:
- One assertion per test (when possible)
- Clear assertion messages
- Test both positive and negative cases

**Why**:
- **Clarity**: Easy to see what failed
- **Debugging**: Clear error messages
- **Completeness**: Tests all scenarios

---

## Why Each Test Category is Important

### Domain Entity Tests

**Why Critical**:
- **Business Logic**: Entities contain core business rules
- **No Dependencies**: Easiest to test (no mocks)
- **Foundation**: All other layers depend on entities
- **Validation**: Ensures data integrity at the core

**Impact of Missing Tests**:
- Invalid data can enter the system
- Business rules may not be enforced
- Bugs propagate to other layers

---

### Service Layer Tests

**Why Critical**:
- **Orchestration**: Services coordinate multiple operations
- **Business Rules**: Complex business logic lives here
- **Integration Points**: Tests how components work together
- **Error Handling**: Ensures proper exception handling

**Impact of Missing Tests**:
- Business logic bugs
- Incorrect error handling
- Integration issues

---

### Repository Tests

**Why Critical**:
- **Data Access**: Tests database queries
- **Mapping**: Verifies entity-model conversion
- **Query Logic**: Ensures correct SQL generation
- **Performance**: Can identify slow queries

**Impact of Missing Tests**:
- Database errors in production
- Incorrect data retrieval
- Performance issues

---

### Controller Tests

**Why Critical**:
- **API Contract**: Tests request/response handling
- **DTO Conversion**: Verifies entity-to-DTO mapping
- **Error Propagation**: Ensures errors reach error handler
- **HTTP Layer**: Tests REST API behavior

**Impact of Missing Tests**:
- API contract violations
- Incorrect HTTP responses
- Poor error messages

---

## Test Execution Strategy

### 1. Pre-Commit Hooks

**Run**: Fast unit tests before commit
**Tests**: Domain and service layer tests
**Why**: Catch errors before code review

---

### 2. CI/CD Pipeline

**Run**: All unit tests on every push
**Tests**: All unit tests
**Why**: Ensure code quality

---

### 3. Pre-Release

**Run**: Full test suite including integration tests
**Tests**: All tests
**Why**: Comprehensive validation before release

---

## Summary

**Testing Pyramid**:
- **Base (Most Tests)**: Domain entity tests (fast, no dependencies)
- **Middle**: Service and repository tests (moderate speed, some mocks)
- **Top (Fewer Tests)**: Controller tests (faster, mostly mocks)

**Key Principles**:
1. Test business logic thoroughly
2. Test edge cases and error conditions
3. Keep tests fast and independent
4. Use mocks for external dependencies
5. Aim for high code coverage

**Expected Outcomes**:
- High confidence in code quality
- Early bug detection
- Easy refactoring
- Living documentation
- Faster development (tests catch errors early)

---

**Document Version**: 1.0  
**Status**: Ready for Implementation  
**Last Updated**: 2024-01-15

