"""
Category API schemas (DTOs).

These Pydantic models define the request/response structure
for category endpoints. They handle validation and serialization.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


class CategoryCreateRequest(BaseModel):
    """
    Request schema for creating a category.
    
    POST /api/v1/categories
    """
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Category name (required, unique)",
        example="Electronics",
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="Optional category description",
        example="Electronic devices and accessories",
    )
    
    @validator("name")
    def validate_name(cls, v: str) -> str:
        """
        Validate and sanitize category name.
        
        - Trim whitespace
        - Ensure not empty after trim
        """
        if not v or not v.strip():
            raise ValueError("Category name cannot be empty")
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
            if v and len(v) > 1000:
                raise ValueError("Description cannot exceed 1000 characters")
        return v
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "name": "Electronics",
                "description": "Electronic devices and accessories",
            }
        }


class CategoryUpdateRequest(BaseModel):
    """
    Request schema for updating a category.
    
    PUT /api/v1/categories/{id}
    """
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Category name (required, unique)",
        example="Electronics & Gadgets",
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="Optional category description",
        example="Updated description",
    )
    
    @validator("name")
    def validate_name(cls, v: str) -> str:
        """Validate and sanitize category name."""
        if not v or not v.strip():
            raise ValueError("Category name cannot be empty")
        return v.strip()
    
    @validator("description")
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """Validate and sanitize description."""
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 1000:
                raise ValueError("Description cannot exceed 1000 characters")
        return v
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "name": "Electronics & Gadgets",
                "description": "Updated description",
            }
        }


class CategoryResponse(BaseModel):
    """
    Response schema for category operations.
    
    Used for:
    - GET /api/v1/categories/{id}
    - POST /api/v1/categories (response)
    - PUT /api/v1/categories/{id} (response)
    - GET /api/v1/categories (list items)
    """
    
    id: UUID = Field(..., description="Category UUID")
    name: str = Field(..., description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        """Pydantic configuration."""
        orm_mode = False  # We're using dict conversion, not ORM
        schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Electronics",
                "description": "Electronic devices and accessories",
                "created_at": "2024-01-15T10:00:00Z",
                "updated_at": "2024-01-15T10:00:00Z",
            }
        }
    
    @classmethod
    def from_entity(cls, category) -> "CategoryResponse":
        """
        Convert domain entity to response DTO.
        
        This method separates domain entities from API responses,
        allowing the API to evolve independently.
        """
        return cls(
            id=category.id,
            name=category.name,
            description=category.description,
            created_at=category.created_at,
            updated_at=category.updated_at,
        )

