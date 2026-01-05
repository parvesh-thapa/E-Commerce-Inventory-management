"""Domain exceptions"""

from .base_exceptions import DomainException
from .domain_exceptions import (
    CategoryNotFoundException,
    DuplicateCategoryNameException,
    ProductNotFoundException,
    DuplicateProductNameException,
    SKUNotFoundException,
    DuplicateSKUCodeException,
)

__all__ = [
    "DomainException",
    "CategoryNotFoundException",
    "DuplicateCategoryNameException",
    "ProductNotFoundException",
    "DuplicateProductNameException",
    "SKUNotFoundException",
    "DuplicateSKUCodeException",
]
