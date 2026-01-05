# REST API Design - E-commerce Inventory Management Service

## Overview

This document defines the REST API endpoints for the Inventory Management Service. All endpoints follow REST best practices with consistent patterns, proper HTTP methods, and standardized error responses.

**Base URL**: `/api/v1`

**Content-Type**: `application/json`

**Authentication**: None (Admin-only, trusted user)

---

## API Design Principles

1. **RESTful URLs**: Use nouns, not verbs. Use plural nouns for collections.
2. **HTTP Methods**: Use proper methods (GET, POST, PUT, PATCH, DELETE)
3. **Status Codes**: Use appropriate HTTP status codes
4. **Consistency**: Uniform patterns across all endpoints
5. **Versioning**: API version in URL (`/api/v1`)
6. **Pagination**: Standard pagination for list endpoints
7. **Error Responses**: Consistent error format
8. **Validation**: Clear validation rules and error messages

---

## Standard Response Formats

### Success Response Format

```json
{
  "data": { ... },
  "message": "Operation successful"  // Optional
}
```

### Error Response Format

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "field": "Additional error details",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  }
}
```

### Paginated Response Format

```json
{
  "data": [ ... ],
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

---

## HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST (resource created) |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Validation errors, malformed request |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Business rule violation (duplicate, constraint) |
| 422 | Unprocessable Entity | Business logic errors |
| 500 | Internal Server Error | Unexpected server errors |

---

## 1. Category Endpoints

### 1.1 List All Categories

**Endpoint**: `GET /api/v1/categories`

**Description**: Retrieve all active (non-deleted) categories.

**Query Parameters**:
- `include_deleted` (optional, boolean, default: `false`): Include soft-deleted categories

**Request**: No request body

**Response**: `200 OK`

```json
{
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Electronics",
      "description": "Electronic devices and accessories",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    },
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "name": "Clothing",
      "description": "Apparel and accessories",
      "created_at": "2024-01-15T10:05:00Z",
      "updated_at": "2024-01-15T10:05:00Z"
    }
  ]
}
```

**Error Responses**:
- `500 Internal Server Error`: Server error

**Validation Rules**: None (list operation)

---

### 1.2 Get Category by ID

**Endpoint**: `GET /api/v1/categories/{category_id}`

**Description**: Retrieve a specific category by ID.

**Path Parameters**:
- `category_id` (UUID, required): Category identifier

**Request**: No request body

**Response**: `200 OK`

```json
{
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Electronics",
    "description": "Electronic devices and accessories",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for category_id",
      "details": {
        "category_id": "invalid-uuid"
      }
    }
  }
  ```
- `404 Not Found`: Category not found
  ```json
  {
    "error": {
      "code": "CATEGORY_NOT_FOUND",
      "message": "Category with ID '550e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "category_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `category_id` must be a valid UUID format

---

### 1.3 Create Category

**Endpoint**: `POST /api/v1/categories`

**Description**: Create a new category.

**Request Body**: `application/json`

```json
{
  "name": "Electronics",
  "description": "Electronic devices and accessories"
}
```

**Request Payload Schema**:
- `name` (string, required): Category name
  - Min length: 1
  - Max length: 255
  - Cannot be empty or whitespace-only
  - Must be unique globally
- `description` (string, optional): Category description
  - Max length: 1000
  - Can be null or empty

**Response**: `201 Created`

```json
{
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Electronics",
    "description": "Electronic devices and accessories",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  },
  "message": "Category created successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "name": ["Name is required", "Name cannot be empty"]
      }
    }
  }
  ```
- `409 Conflict`: Duplicate category name
  ```json
  {
    "error": {
      "code": "DUPLICATE_CATEGORY_NAME",
      "message": "Category with name 'Electronics' already exists",
      "details": {
        "name": "Electronics"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `name`: Required, 1-255 characters, non-empty, trimmed
- `description`: Optional, max 1000 characters
- `name` must be unique (checked at database level)

---

### 1.4 Update Category

**Endpoint**: `PUT /api/v1/categories/{category_id}`

**Description**: Update an existing category (full update - all fields required).

**Path Parameters**:
- `category_id` (UUID, required): Category identifier

**Request Body**: `application/json`

```json
{
  "name": "Electronics & Gadgets",
  "description": "Updated description for electronic devices"
}
```

**Request Payload Schema**:
- `name` (string, required): Category name
  - Min length: 1
  - Max length: 255
  - Cannot be empty or whitespace-only
  - Must be unique globally (excluding current category)
- `description` (string, optional): Category description
  - Max length: 1000
  - Can be null or empty

**Response**: `200 OK`

```json
{
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Electronics & Gadgets",
    "description": "Updated description for electronic devices",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  },
  "message": "Category updated successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID or validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "name": ["Name is required"]
      }
    }
  }
  ```
- `404 Not Found`: Category not found
  ```json
  {
    "error": {
      "code": "CATEGORY_NOT_FOUND",
      "message": "Category with ID '550e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "category_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `409 Conflict`: Duplicate category name
  ```json
  {
    "error": {
      "code": "DUPLICATE_CATEGORY_NAME",
      "message": "Category with name 'Electronics' already exists",
      "details": {
        "name": "Electronics"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `category_id` must be a valid UUID
- `name`: Required, 1-255 characters, non-empty, trimmed
- `description`: Optional, max 1000 characters
- `name` must be unique (excluding current category)

---

### 1.5 Delete Category

**Endpoint**: `DELETE /api/v1/categories/{category_id}`

**Description**: Soft delete a category (sets `deleted_at` timestamp).

**Path Parameters**:
- `category_id` (UUID, required): Category identifier

**Request**: No request body

**Response**: `204 No Content`

(No response body)

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for category_id"
    }
  }
  ```
- `404 Not Found`: Category not found
  ```json
  {
    "error": {
      "code": "CATEGORY_NOT_FOUND",
      "message": "Category with ID '550e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "category_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `409 Conflict`: Category has products
  ```json
  {
    "error": {
      "code": "CATEGORY_HAS_PRODUCTS",
      "message": "Cannot delete category with ID '550e8400-e29b-41d4-a716-446655440000' because it has associated products",
      "details": {
        "category_id": "550e8400-e29b-41d4-a716-446655440000",
        "product_count": 15
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `category_id` must be a valid UUID
- Category must exist
- Category must not have any products (business rule)

**Business Rule**: Cannot delete a category if it has products. Delete or reassign products first.

---

## 2. Product Endpoints

### 2.1 List Products

**Endpoint**: `GET /api/v1/products`

**Description**: Retrieve products with optional filtering, searching, and pagination.

**Query Parameters**:
- `page` (integer, optional, default: `1`): Page number (>= 1)
- `page_size` (integer, optional, default: `20`): Items per page (1-100)
- `category_id` (UUID, optional): Filter by category ID
- `search` (string, optional): Search products by name (case-insensitive, partial match)
- `include_deleted` (boolean, optional, default: `false`): Include soft-deleted products

**Request**: No request body

**Response**: `200 OK`

```json
{
  "data": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440000",
      "name": "iPhone 15",
      "description": "Latest iPhone model",
      "category_id": "550e8400-e29b-41d4-a716-446655440000",
      "category_name": "Electronics",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    },
    {
      "id": "880e8400-e29b-41d4-a716-446655440001",
      "name": "Samsung Galaxy S24",
      "description": "Latest Samsung flagship",
      "category_id": "550e8400-e29b-41d4-a716-446655440000",
      "category_name": "Electronics",
      "created_at": "2024-01-15T10:05:00Z",
      "updated_at": "2024-01-15T10:05:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 45,
    "total_pages": 3,
    "has_next": true,
    "has_previous": false
  }
}
```

**Error Responses**:
- `400 Bad Request`: Invalid query parameters
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Invalid query parameters",
      "details": {
        "page": ["Page must be >= 1"],
        "page_size": ["Page size must be between 1 and 100"],
        "category_id": ["Invalid UUID format"]
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `page`: Must be >= 1, default: 1
- `page_size`: Must be between 1 and 100, default: 20
- `category_id`: Must be valid UUID if provided
- `search`: Trimmed, case-insensitive partial match on product name

**Query Examples**:
- `GET /api/v1/products?page=1&page_size=10`
- `GET /api/v1/products?category_id=550e8400-e29b-41d4-a716-446655440000`
- `GET /api/v1/products?search=iPhone`
- `GET /api/v1/products?category_id=550e8400-e29b-41d4-a716-446655440000&search=iPhone&page=1&page_size=20`

---

### 2.2 Get Product by ID

**Endpoint**: `GET /api/v1/products/{product_id}`

**Description**: Retrieve a specific product by ID.

**Path Parameters**:
- `product_id` (UUID, required): Product identifier

**Request**: No request body

**Response**: `200 OK`

```json
{
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440000",
    "name": "iPhone 15",
    "description": "Latest iPhone model",
    "category_id": "550e8400-e29b-41d4-a716-446655440000",
    "category_name": "Electronics",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for product_id"
    }
  }
  ```
- `404 Not Found`: Product not found
  ```json
  {
    "error": {
      "code": "PRODUCT_NOT_FOUND",
      "message": "Product with ID '770e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "product_id": "770e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `product_id` must be a valid UUID format

---

### 2.3 Create Product

**Endpoint**: `POST /api/v1/products`

**Description**: Create a new product.

**Request Body**: `application/json`

```json
{
  "name": "iPhone 15",
  "description": "Latest iPhone model with A17 chip",
  "category_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Request Payload Schema**:
- `name` (string, required): Product name
  - Min length: 1
  - Max length: 255
  - Cannot be empty or whitespace-only
  - Must be unique within category
- `description` (string, optional): Product description
  - Max length: 2000
  - Can be null or empty
- `category_id` (UUID, required): Category identifier
  - Must be a valid UUID
  - Category must exist

**Response**: `201 Created`

```json
{
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440000",
    "name": "iPhone 15",
    "description": "Latest iPhone model with A17 chip",
    "category_id": "550e8400-e29b-41d4-a716-446655440000",
    "category_name": "Electronics",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  },
  "message": "Product created successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "name": ["Name is required"],
        "category_id": ["Category ID is required", "Invalid UUID format"]
      }
    }
  }
  ```
- `404 Not Found`: Category not found
  ```json
  {
    "error": {
      "code": "CATEGORY_NOT_FOUND",
      "message": "Category with ID '550e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "category_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `409 Conflict`: Duplicate product name in category
  ```json
  {
    "error": {
      "code": "DUPLICATE_PRODUCT_NAME",
      "message": "Product with name 'iPhone 15' already exists in this category",
      "details": {
        "name": "iPhone 15",
        "category_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `name`: Required, 1-255 characters, non-empty, trimmed
- `description`: Optional, max 2000 characters
- `category_id`: Required, valid UUID, category must exist
- `name` must be unique within category (composite unique constraint)

---

### 2.4 Update Product

**Endpoint**: `PUT /api/v1/products/{product_id}`

**Description**: Update an existing product (full update - all fields required).

**Path Parameters**:
- `product_id` (UUID, required): Product identifier

**Request Body**: `application/json`

```json
{
  "name": "iPhone 15 Pro",
  "description": "Updated description",
  "category_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Request Payload Schema**:
- `name` (string, required): Product name
  - Min length: 1
  - Max length: 255
  - Cannot be empty or whitespace-only
  - Must be unique within category (excluding current product)
- `description` (string, optional): Product description
  - Max length: 2000
  - Can be null or empty
- `category_id` (UUID, required): Category identifier
  - Must be a valid UUID
  - Category must exist

**Response**: `200 OK`

```json
{
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440000",
    "name": "iPhone 15 Pro",
    "description": "Updated description",
    "category_id": "550e8400-e29b-41d4-a716-446655440000",
    "category_name": "Electronics",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  },
  "message": "Product updated successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID or validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "name": ["Name is required"]
      }
    }
  }
  ```
- `404 Not Found`: Product or category not found
  ```json
  {
    "error": {
      "code": "PRODUCT_NOT_FOUND",
      "message": "Product with ID '770e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "product_id": "770e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `409 Conflict`: Duplicate product name in category
  ```json
  {
    "error": {
      "code": "DUPLICATE_PRODUCT_NAME",
      "message": "Product with name 'iPhone 15' already exists in this category",
      "details": {
        "name": "iPhone 15",
        "category_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `product_id` must be a valid UUID
- `name`: Required, 1-255 characters, non-empty, trimmed
- `description`: Optional, max 2000 characters
- `category_id`: Required, valid UUID, category must exist
- `name` must be unique within category (excluding current product)

---

### 2.5 Delete Product

**Endpoint**: `DELETE /api/v1/products/{product_id}`

**Description**: Soft delete a product (sets `deleted_at` timestamp). This will cascade delete all SKUs.

**Path Parameters**:
- `product_id` (UUID, required): Product identifier

**Request**: No request body

**Response**: `204 No Content`

(No response body)

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for product_id"
    }
  }
  ```
- `404 Not Found`: Product not found
  ```json
  {
    "error": {
      "code": "PRODUCT_NOT_FOUND",
      "message": "Product with ID '770e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "product_id": "770e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `product_id` must be a valid UUID
- Product must exist

**Note**: Deleting a product will cascade delete all associated SKUs (soft delete). This is a business decision based on the relationship design.

---

## 3. SKU Endpoints

### 3.1 List SKUs for a Product

**Endpoint**: `GET /api/v1/products/{product_id}/skus`

**Description**: Retrieve all SKUs for a specific product.

**Path Parameters**:
- `product_id` (UUID, required): Product identifier

**Query Parameters**:
- `include_deleted` (boolean, optional, default: `false`): Include soft-deleted SKUs

**Request**: No request body

**Response**: `200 OK`

```json
{
  "data": [
    {
      "id": "990e8400-e29b-41d4-a716-446655440000",
      "sku_code": "IPHONE15-128GB-BLACK",
      "product_id": "770e8400-e29b-41d4-a716-446655440000",
      "product_name": "iPhone 15",
      "size": "128GB",
      "color": "Black",
      "price": "999.99",
      "stock_quantity": 50,
      "reorder_level": 10,
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    },
    {
      "id": "aa0e8400-e29b-41d4-a716-446655440001",
      "sku_code": "IPHONE15-256GB-BLACK",
      "product_id": "770e8400-e29b-41d4-a716-446655440000",
      "product_name": "iPhone 15",
      "size": "256GB",
      "color": "Black",
      "price": "1099.99",
      "stock_quantity": 30,
      "reorder_level": 10,
      "created_at": "2024-01-15T10:05:00Z",
      "updated_at": "2024-01-15T10:05:00Z"
    }
  ]
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for product_id"
    }
  }
  ```
- `404 Not Found`: Product not found
  ```json
  {
    "error": {
      "code": "PRODUCT_NOT_FOUND",
      "message": "Product with ID '770e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "product_id": "770e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `product_id` must be a valid UUID
- Product must exist

---

### 3.2 Get SKU by ID

**Endpoint**: `GET /api/v1/skus/{sku_id}`

**Description**: Retrieve a specific SKU by ID.

**Path Parameters**:
- `sku_id` (UUID, required): SKU identifier

**Request**: No request body

**Response**: `200 OK`

```json
{
  "data": {
    "id": "990e8400-e29b-41d4-a716-446655440000",
    "sku_code": "IPHONE15-128GB-BLACK",
    "product_id": "770e8400-e29b-41d4-a716-446655440000",
    "product_name": "iPhone 15",
    "size": "128GB",
    "color": "Black",
    "price": "999.99",
    "stock_quantity": 50,
    "reorder_level": 10,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for sku_id"
    }
  }
  ```
- `404 Not Found`: SKU not found
  ```json
  {
    "error": {
      "code": "SKU_NOT_FOUND",
      "message": "SKU with ID '990e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "sku_id": "990e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `sku_id` must be a valid UUID

---

### 3.3 Add SKU to Product

**Endpoint**: `POST /api/v1/products/{product_id}/skus`

**Description**: Create a new SKU for a product.

**Path Parameters**:
- `product_id` (UUID, required): Product identifier

**Request Body**: `application/json`

```json
{
  "sku_code": "IPHONE15-128GB-BLACK",
  "size": "128GB",
  "color": "Black",
  "price": "999.99",
  "stock_quantity": 50,
  "reorder_level": 10
}
```

**Request Payload Schema**:
- `sku_code` (string, required): SKU code
  - Min length: 1
  - Max length: 100
  - Cannot be empty or whitespace-only
  - Must be globally unique
  - Typically uppercase, alphanumeric with hyphens/underscores
- `size` (string, optional): Size variant
  - Max length: 50
  - Can be null or empty
- `color` (string, optional): Color variant
  - Max length: 50
  - Can be null or empty
- `price` (decimal/string, required): Price
  - Must be > 0
  - Maximum 2 decimal places
  - Format: "999.99" or 999.99
- `stock_quantity` (integer, optional, default: 0): Current stock
  - Must be >= 0
  - Default: 0
- `reorder_level` (integer, optional, default: 0): Reorder threshold
  - Must be >= 0
  - Default: 0

**Response**: `201 Created`

```json
{
  "data": {
    "id": "990e8400-e29b-41d4-a716-446655440000",
    "sku_code": "IPHONE15-128GB-BLACK",
    "product_id": "770e8400-e29b-41d4-a716-446655440000",
    "product_name": "iPhone 15",
    "size": "128GB",
    "color": "Black",
    "price": "999.99",
    "stock_quantity": 50,
    "reorder_level": 10,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  },
  "message": "SKU created successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "sku_code": ["SKU code is required"],
        "price": ["Price must be greater than 0"],
        "stock_quantity": ["Stock quantity cannot be negative"]
      }
    }
  }
  ```
- `404 Not Found`: Product not found
  ```json
  {
    "error": {
      "code": "PRODUCT_NOT_FOUND",
      "message": "Product with ID '770e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "product_id": "770e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `409 Conflict`: Duplicate SKU code
  ```json
  {
    "error": {
      "code": "DUPLICATE_SKU_CODE",
      "message": "SKU with code 'IPHONE15-128GB-BLACK' already exists",
      "details": {
        "sku_code": "IPHONE15-128GB-BLACK"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `product_id` must be a valid UUID
- Product must exist
- `sku_code`: Required, 1-100 characters, non-empty, trimmed, globally unique
- `size`: Optional, max 50 characters
- `color`: Optional, max 50 characters
- `price`: Required, > 0, max 2 decimal places
- `stock_quantity`: Optional, >= 0, default: 0
- `reorder_level`: Optional, >= 0, default: 0

---

### 3.4 Update SKU

**Endpoint**: `PUT /api/v1/skus/{sku_id}`

**Description**: Update an existing SKU (full update - all fields required).

**Path Parameters**:
- `sku_id` (UUID, required): SKU identifier

**Request Body**: `application/json`

```json
{
  "sku_code": "IPHONE15-128GB-BLACK-UPDATED",
  "size": "128GB",
  "color": "Space Black",
  "price": "949.99",
  "stock_quantity": 45,
  "reorder_level": 15
}
```

**Request Payload Schema**:
- `sku_code` (string, required): SKU code
  - Min length: 1
  - Max length: 100
  - Cannot be empty or whitespace-only
  - Must be globally unique (excluding current SKU)
- `size` (string, optional): Size variant
  - Max length: 50
  - Can be null or empty
- `color` (string, optional): Color variant
  - Max length: 50
  - Can be null or empty
- `price` (decimal/string, required): Price
  - Must be > 0
  - Maximum 2 decimal places
- `stock_quantity` (integer, required): Current stock
  - Must be >= 0
- `reorder_level` (integer, required): Reorder threshold
  - Must be >= 0

**Response**: `200 OK`

```json
{
  "data": {
    "id": "990e8400-e29b-41d4-a716-446655440000",
    "sku_code": "IPHONE15-128GB-BLACK-UPDATED",
    "product_id": "770e8400-e29b-41d4-a716-446655440000",
    "product_name": "iPhone 15",
    "size": "128GB",
    "color": "Space Black",
    "price": "949.99",
    "stock_quantity": 45,
    "reorder_level": 15,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
  },
  "message": "SKU updated successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID or validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "sku_code": ["SKU code is required"],
        "price": ["Price must be greater than 0"]
      }
    }
  }
  ```
- `404 Not Found`: SKU not found
  ```json
  {
    "error": {
      "code": "SKU_NOT_FOUND",
      "message": "SKU with ID '990e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "sku_id": "990e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `409 Conflict`: Duplicate SKU code
  ```json
  {
    "error": {
      "code": "DUPLICATE_SKU_CODE",
      "message": "SKU with code 'IPHONE15-128GB-BLACK' already exists",
      "details": {
        "sku_code": "IPHONE15-128GB-BLACK"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `sku_id` must be a valid UUID
- SKU must exist
- `sku_code`: Required, 1-100 characters, non-empty, trimmed, globally unique (excluding current SKU)
- `size`: Optional, max 50 characters
- `color`: Optional, max 50 characters
- `price`: Required, > 0, max 2 decimal places
- `stock_quantity`: Required, >= 0
- `reorder_level`: Required, >= 0

**Note**: `product_id` cannot be changed via this endpoint. To move a SKU to a different product, delete and recreate it.

---

### 3.5 Update SKU Stock Quantity (Partial Update)

**Endpoint**: `PATCH /api/v1/skus/{sku_id}/stock`

**Description**: Update only the stock quantity of a SKU (partial update).

**Path Parameters**:
- `sku_id` (UUID, required): SKU identifier

**Request Body**: `application/json`

```json
{
  "stock_quantity": 75
}
```

**Request Payload Schema**:
- `stock_quantity` (integer, required): New stock quantity
  - Must be >= 0

**Response**: `200 OK`

```json
{
  "data": {
    "id": "990e8400-e29b-41d4-a716-446655440000",
    "sku_code": "IPHONE15-128GB-BLACK",
    "product_id": "770e8400-e29b-41d4-a716-446655440000",
    "product_name": "iPhone 15",
    "size": "128GB",
    "color": "Black",
    "price": "999.99",
    "stock_quantity": 75,
    "reorder_level": 10,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:35:00Z"
  },
  "message": "Stock quantity updated successfully"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid UUID or validation errors
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed",
      "details": {
        "stock_quantity": ["Stock quantity is required", "Stock quantity cannot be negative"]
      }
    }
  }
  ```
- `404 Not Found`: SKU not found
  ```json
  {
    "error": {
      "code": "SKU_NOT_FOUND",
      "message": "SKU with ID '990e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "sku_id": "990e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `sku_id` must be a valid UUID
- SKU must exist
- `stock_quantity`: Required, >= 0

**Rationale**: Separate endpoint for stock updates is common in inventory systems for:
- Frequent stock updates (separate from full SKU updates)
- Better performance (only update one field)
- Clearer intent in API design

---

### 3.6 Delete SKU

**Endpoint**: `DELETE /api/v1/skus/{sku_id}`

**Description**: Soft delete a SKU (sets `deleted_at` timestamp).

**Path Parameters**:
- `sku_id` (UUID, required): SKU identifier

**Request**: No request body

**Response**: `204 No Content`

(No response body)

**Error Responses**:
- `400 Bad Request`: Invalid UUID format
  ```json
  {
    "error": {
      "code": "INVALID_UUID",
      "message": "Invalid UUID format for sku_id"
    }
  }
  ```
- `404 Not Found`: SKU not found
  ```json
  {
    "error": {
      "code": "SKU_NOT_FOUND",
      "message": "SKU with ID '990e8400-e29b-41d4-a716-446655440000' not found",
      "details": {
        "sku_id": "990e8400-e29b-41d4-a716-446655440000"
      }
    }
  }
  ```
- `500 Internal Server Error`: Server error

**Validation Rules**:
- `sku_id` must be a valid UUID
- SKU must exist

---

## 4. Error Code Reference

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `INVALID_UUID` | 400 | Invalid UUID format |
| `VALIDATION_ERROR` | 400 | Request validation failed |
| `CATEGORY_NOT_FOUND` | 404 | Category doesn't exist |
| `PRODUCT_NOT_FOUND` | 404 | Product doesn't exist |
| `SKU_NOT_FOUND` | 404 | SKU doesn't exist |
| `DUPLICATE_CATEGORY_NAME` | 409 | Category name already exists |
| `DUPLICATE_PRODUCT_NAME` | 409 | Product name already exists in category |
| `DUPLICATE_SKU_CODE` | 409 | SKU code already exists |
| `CATEGORY_HAS_PRODUCTS` | 409 | Cannot delete category with products |

---

## 5. REST Best Practices Applied

### 5.1 URL Design
- ✅ **Nouns, not verbs**: `/categories`, not `/getCategories`
- ✅ **Plural nouns**: `/products`, not `/product`
- ✅ **Hierarchical resources**: `/products/{id}/skus` for nested resources
- ✅ **Consistent patterns**: All endpoints follow same structure

### 5.2 HTTP Methods
- ✅ **GET**: Retrieve resources (idempotent, safe)
- ✅ **POST**: Create resources (not idempotent)
- ✅ **PUT**: Full update (idempotent)
- ✅ **PATCH**: Partial update (idempotent)
- ✅ **DELETE**: Delete resources (idempotent)

### 5.3 Status Codes
- ✅ **200 OK**: Successful GET, PUT, PATCH
- ✅ **201 Created**: Successful POST
- ✅ **204 No Content**: Successful DELETE
- ✅ **400 Bad Request**: Validation errors
- ✅ **404 Not Found**: Resource not found
- ✅ **409 Conflict**: Business rule violations
- ✅ **422 Unprocessable Entity**: Business logic errors

### 5.4 Request/Response
- ✅ **JSON**: All requests/responses use JSON
- ✅ **Consistent format**: Standardized success/error responses
- ✅ **Include related data**: Product responses include category_name
- ✅ **Pagination**: Standard pagination format for lists

### 5.5 Validation
- ✅ **Input validation**: All inputs validated
- ✅ **Clear error messages**: Specific validation errors
- ✅ **Database constraints**: Additional validation at DB level

---

## 6. API Endpoint Summary

### Categories
- `GET /api/v1/categories` - List all categories
- `GET /api/v1/categories/{id}` - Get category by ID
- `POST /api/v1/categories` - Create category
- `PUT /api/v1/categories/{id}` - Update category
- `DELETE /api/v1/categories/{id}` - Delete category

### Products
- `GET /api/v1/products` - List products (with search, filter, pagination)
- `GET /api/v1/products/{id}` - Get product by ID
- `POST /api/v1/products` - Create product
- `PUT /api/v1/products/{id}` - Update product
- `DELETE /api/v1/products/{id}` - Delete product

### SKUs
- `GET /api/v1/products/{product_id}/skus` - List SKUs for product
- `GET /api/v1/skus/{id}` - Get SKU by ID
- `POST /api/v1/products/{product_id}/skus` - Add SKU to product
- `PUT /api/v1/skus/{id}` - Update SKU
- `PATCH /api/v1/skus/{id}/stock` - Update stock quantity
- `DELETE /api/v1/skus/{id}` - Delete SKU

**Total Endpoints**: 16

---

## 7. Implementation Notes

### 7.1 Pagination
- Default: `page=1`, `page_size=20`
- Maximum `page_size`: 100
- Calculate `total_pages = ceil(total_items / page_size)`
- `has_next = page < total_pages`
- `has_previous = page > 1`

### 7.2 Search
- Case-insensitive partial match
- Search on product name only
- Use database `ILIKE` or `LIKE` (case-insensitive)
- Trim search query before processing

### 7.3 Filtering
- Filter by `category_id` using WHERE clause
- Combine with search and pagination
- Validate `category_id` is valid UUID

### 7.4 Soft Delete
- Filter by `deleted_at IS NULL` by default
- Use `include_deleted=true` query parameter to include deleted records
- Soft delete sets `deleted_at = CURRENT_TIMESTAMP`

### 7.5 Price Format
- Store as `DECIMAL(10,2)` in database
- Return as string in JSON (avoid floating-point precision issues)
- Accept as string or number in requests (convert to Decimal)

### 7.6 Timestamps
- All timestamps in ISO 8601 format: `2024-01-15T10:00:00Z`
- UTC timezone
- Auto-set `created_at` and `updated_at` in database

---

## 8. Testing Considerations

### 8.1 Test Cases
- ✅ Valid requests (happy path)
- ✅ Invalid UUID formats
- ✅ Missing required fields
- ✅ Validation errors (length, format, constraints)
- ✅ Duplicate names/codes (409 Conflict)
- ✅ Not found scenarios (404)
- ✅ Business rule violations (409 Conflict)
- ✅ Pagination edge cases (page 0, negative, beyond total)
- ✅ Search with special characters
- ✅ Soft delete behavior

### 8.2 Integration Tests
- Create category → Create product → Create SKU (full flow)
- Delete category with products (should fail)
- Delete product (should cascade delete SKUs)
- Search and filter combinations
- Pagination with various page sizes

---

**Document Version**: 1.0  
**Status**: Ready for Implementation  
**Last Updated**: 2024-01-15

