"""
Product API schemas (DTOs).

These Pydantic models define the request/response structure
for product endpoints. They handle validation and serialization.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


class ProductCreateRequest(BaseModel):
    """
    Request schema for creating a product.
    
    POST /api/v1/products
    """
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Product name (required, unique within category)",
        example="iPhone 15",
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Optional product description",
        example="Latest iPhone model with A17 chip",
    )
    category_id: UUID = Field(
        ...,
        description="Category UUID (required, category must exist)",
        example="550e8400-e29b-41d4-a716-446655440000",
    )
    
    @validator("name")
    def validate_name(cls, v: str) -> str:
        """
        Validate and sanitize product name.
        
        - Trim whitespace
        - Ensure not empty after trim
        """
        if not v or not v.strip():
            raise ValueError("Product name cannot be empty")
        return v.strip()
    
    @validator("description")
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """
        Validate and sanitize description.
        
        - Trim whitespace if provided
        - Return None if empty after trim
        """
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 2000:
                raise ValueError("Description cannot exceed 2000 characters")
        return v
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "name": "iPhone 15",
                "description": "Latest iPhone model with A17 chip",
                "category_id": "550e8400-e29b-41d4-a716-446655440000",
            }
        }


class ProductUpdateRequest(BaseModel):
    """
    Request schema for updating a product.
    
    PUT /api/v1/products/{id}
    """
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Product name (required, unique within category)",
        example="iPhone 15 Pro",
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Optional product description",
        example="Updated description",
    )
    category_id: UUID = Field(
        ...,
        description="Category UUID (required, category must exist)",
        example="550e8400-e29b-41d4-a716-446655440000",
    )
    
    @validator("name")
    def validate_name(cls, v: str) -> str:
        """Validate and sanitize product name."""
        if not v or not v.strip():
            raise ValueError("Product name cannot be empty")
        return v.strip()
    
    @validator("description")
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """Validate and sanitize description."""
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 2000:
                raise ValueError("Description cannot exceed 2000 characters")
        return v
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "name": "iPhone 15 Pro",
                "description": "Updated description",
                "category_id": "550e8400-e29b-41d4-a716-446655440000",
            }
        }


class ProductResponse(BaseModel):
    """
    Response schema for product operations.
    
    Used for:
    - GET /api/v1/products/{id}
    - POST /api/v1/products (response)
    - PUT /api/v1/products/{id} (response)
    - GET /api/v1/products (list items)
    """
    
    id: UUID = Field(..., description="Product UUID")
    name: str = Field(..., description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    category_id: UUID = Field(..., description="Category UUID")
    category_name: Optional[str] = Field(None, description="Category name (if loaded)")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        """Pydantic configuration."""
        orm_mode = False  # We're using dict conversion, not ORM
        schema_extra = {
            "example": {
                "id": "770e8400-e29b-41d4-a716-446655440000",
                "name": "iPhone 15",
                "description": "Latest iPhone model with A17 chip",
                "category_id": "550e8400-e29b-41d4-a716-446655440000",
                "category_name": "Electronics",
                "created_at": "2024-01-15T10:00:00Z",
                "updated_at": "2024-01-15T10:00:00Z",
            }
        }
    
    @classmethod
    def from_entity(cls, product, category_name: Optional[str] = None) -> "ProductResponse":
        """
        Convert domain entity to response DTO.
        
        This method separates domain entities from API responses,
        allowing the API to evolve independently.
        
        Args:
            product: Product domain entity
            category_name: Optional category name (if loaded)
        """
        return cls(
            id=product.id,
            name=product.name,
            description=product.description,
            category_id=product.category_id,
            category_name=category_name,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )

