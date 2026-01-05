"""
SKU API schemas (DTOs).

These Pydantic models define the request/response structure
for SKU endpoints. They handle validation and serialization.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


class SKUCreateRequest(BaseModel):
    """
    Request schema for creating a SKU.
    
    POST /api/v1/products/{product_id}/skus
    """
    
    sku_code: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="SKU code (required, globally unique)",
        example="IPHONE15-128GB-BLACK",
    )
    price: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="Price (required, must be > 0, max 2 decimal places)",
        example="999.99",
    )
    stock_quantity: int = Field(
        0,
        ge=0,
        description="Current stock quantity (default: 0, must be >= 0)",
        example=50,
    )
    reorder_level: int = Field(
        0,
        ge=0,
        description="Reorder threshold (default: 0, must be >= 0)",
        example=10,
    )
    size: Optional[str] = Field(
        None,
        max_length=50,
        description="Optional size variant",
        example="128GB",
    )
    color: Optional[str] = Field(
        None,
        max_length=50,
        description="Optional color variant",
        example="Black",
    )
    
    @validator("sku_code")
    def validate_sku_code(cls, v: str) -> str:
        """
        Validate and sanitize SKU code.
        
        - Trim whitespace
        - Ensure not empty after trim
        """
        if not v or not v.strip():
            raise ValueError("SKU code cannot be empty")
        return v.strip()
    
    @validator("price")
    def validate_price(cls, v: Decimal) -> Decimal:
        """
        Validate price.
        
        - Must be > 0 (handled by Field(gt=0))
        - Max 2 decimal places (handled by Field(decimal_places=2))
        """
        if v <= 0:
            raise ValueError("Price must be greater than 0")
        # Check decimal places
        if v.as_tuple().exponent < -2:
            raise ValueError("Price cannot have more than 2 decimal places")
        return v
    
    @validator("size")
    def validate_size(cls, v: Optional[str]) -> Optional[str]:
        """Validate and sanitize size."""
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 50:
                raise ValueError("Size cannot exceed 50 characters")
        return v
    
    @validator("color")
    def validate_color(cls, v: Optional[str]) -> Optional[str]:
        """Validate and sanitize color."""
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 50:
                raise ValueError("Color cannot exceed 50 characters")
        return v
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "sku_code": "IPHONE15-128GB-BLACK",
                "price": "999.99",
                "stock_quantity": 50,
                "reorder_level": 10,
                "size": "128GB",
                "color": "Black",
            }
        }


class SKUUpdateRequest(BaseModel):
    """
    Request schema for updating a SKU.
    
    PUT /api/v1/skus/{id}
    """
    
    sku_code: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="SKU code (required, globally unique)",
        example="IPHONE15-128GB-BLACK-UPDATED",
    )
    price: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="Price (required, must be > 0, max 2 decimal places)",
        example="949.99",
    )
    stock_quantity: int = Field(
        ...,
        ge=0,
        description="Current stock quantity (required, must be >= 0)",
        example=45,
    )
    reorder_level: int = Field(
        ...,
        ge=0,
        description="Reorder threshold (required, must be >= 0)",
        example=15,
    )
    size: Optional[str] = Field(
        None,
        max_length=50,
        description="Optional size variant",
        example="128GB",
    )
    color: Optional[str] = Field(
        None,
        max_length=50,
        description="Optional color variant",
        example="Space Black",
    )
    
    @validator("sku_code")
    def validate_sku_code(cls, v: str) -> str:
        """Validate and sanitize SKU code."""
        if not v or not v.strip():
            raise ValueError("SKU code cannot be empty")
        return v.strip()
    
    @validator("price")
    def validate_price(cls, v: Decimal) -> Decimal:
        """Validate price."""
        if v <= 0:
            raise ValueError("Price must be greater than 0")
        if v.as_tuple().exponent < -2:
            raise ValueError("Price cannot have more than 2 decimal places")
        return v
    
    @validator("size")
    def validate_size(cls, v: Optional[str]) -> Optional[str]:
        """Validate and sanitize size."""
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 50:
                raise ValueError("Size cannot exceed 50 characters")
        return v
    
    @validator("color")
    def validate_color(cls, v: Optional[str]) -> Optional[str]:
        """Validate and sanitize color."""
        if v is not None:
            v = v.strip() if v else None
            if v and len(v) > 50:
                raise ValueError("Color cannot exceed 50 characters")
        return v
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "sku_code": "IPHONE15-128GB-BLACK-UPDATED",
                "price": "949.99",
                "stock_quantity": 45,
                "reorder_level": 15,
                "size": "128GB",
                "color": "Space Black",
            }
        }


class SKUStockUpdateRequest(BaseModel):
    """
    Request schema for updating SKU stock quantity only.
    
    PATCH /api/v1/skus/{id}/stock
    """
    
    stock_quantity: int = Field(
        ...,
        ge=0,
        description="New stock quantity (required, must be >= 0)",
        example=75,
    )
    
    class Config:
        """Pydantic configuration."""
        schema_extra = {
            "example": {
                "stock_quantity": 75,
            }
        }


class SKUResponse(BaseModel):
    """
    Response schema for SKU operations.
    
    Used for:
    - GET /api/v1/skus/{id}
    - POST /api/v1/products/{product_id}/skus (response)
    - PUT /api/v1/skus/{id} (response)
    - PATCH /api/v1/skus/{id}/stock (response)
    - GET /api/v1/products/{product_id}/skus (list items)
    """
    
    id: UUID = Field(..., description="SKU UUID")
    sku_code: str = Field(..., description="SKU code")
    product_id: UUID = Field(..., description="Product UUID")
    product_name: Optional[str] = Field(None, description="Product name (if loaded)")
    price: str = Field(..., description="Price as string (to avoid floating-point issues)")
    stock_quantity: int = Field(..., description="Current stock quantity")
    reorder_level: int = Field(..., description="Reorder threshold")
    size: Optional[str] = Field(None, description="Size variant")
    color: Optional[str] = Field(None, description="Color variant")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        """Pydantic configuration."""
        orm_mode = False
        schema_extra = {
            "example": {
                "id": "990e8400-e29b-41d4-a716-446655440000",
                "sku_code": "IPHONE15-128GB-BLACK",
                "product_id": "770e8400-e29b-41d4-a716-446655440000",
                "product_name": "iPhone 15",
                "price": "999.99",
                "stock_quantity": 50,
                "reorder_level": 10,
                "size": "128GB",
                "color": "Black",
                "created_at": "2024-01-15T10:00:00Z",
                "updated_at": "2024-01-15T10:00:00Z",
            }
        }
    
    @classmethod
    def from_entity(cls, sku, product_name: Optional[str] = None) -> "SKUResponse":
        """
        Convert domain entity to response DTO.
        
        This method separates domain entities from API responses,
        allowing the API to evolve independently.
        
        Args:
            sku: SKU domain entity
            product_name: Optional product name (if loaded)
        """
        return cls(
            id=sku.id,
            sku_code=sku.sku_code,
            product_id=sku.product_id,
            product_name=product_name,
            price=str(sku.price),  # Convert Decimal to string
            stock_quantity=sku.stock_quantity,
            reorder_level=sku.reorder_level,
            size=sku.size,
            color=sku.color,
            created_at=sku.created_at,
            updated_at=sku.updated_at,
        )

