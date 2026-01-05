"""Domain-specific exceptions"""

from uuid import UUID
from .base_exceptions import DomainException


class CategoryNotFoundException(DomainException):
    """
    Raised when a category with the given ID is not found.
    
    This is a domain exception because "category not found"
    is a business rule violation, not a technical error.
    """
    
    def __init__(self, category_id: UUID):
        self.category_id = category_id
        super().__init__(f"Category with ID '{category_id}' not found")


class DuplicateCategoryNameException(DomainException):
    """
    Raised when attempting to create/update a category with
    a name that already exists.
    
    Category names must be globally unique (business rule).
    """
    
    def __init__(self, name: str):
        self.name = name
        super().__init__(f"Category with name '{name}' already exists")


class ProductNotFoundException(DomainException):
    """
    Raised when a product with the given ID is not found.
    """
    
    def __init__(self, product_id: UUID):
        self.product_id = product_id
        super().__init__(f"Product with ID '{product_id}' not found")


class DuplicateProductNameException(DomainException):
    """
    Raised when attempting to create/update a product with
    a name that already exists in the same category.
    
    Product names must be unique within a category (business rule).
    """
    
    def __init__(self, name: str, category_id: UUID):
        self.name = name
        self.category_id = category_id
        super().__init__(
            f"Product with name '{name}' already exists in category '{category_id}'"
        )


class SKUNotFoundException(DomainException):
    """
    Raised when a SKU with the given ID is not found.
    """
    
    def __init__(self, sku_id: UUID):
        self.sku_id = sku_id
        super().__init__(f"SKU with ID '{sku_id}' not found")


class DuplicateSKUCodeException(DomainException):
    """
    Raised when attempting to create/update a SKU with
    a code that already exists globally.
    
    SKU codes must be globally unique (business rule).
    """
    
    def __init__(self, sku_code: str):
        self.sku_code = sku_code
        super().__init__(f"SKU with code '{sku_code}' already exists")
