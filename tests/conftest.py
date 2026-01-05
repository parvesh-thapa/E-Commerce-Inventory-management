"""
Pytest configuration and shared fixtures.
"""

import pytest
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from src.domain.entities.category import Category
from src.domain.entities.product import Product
from src.domain.entities.sku import SKU


# Category Fixtures
@pytest.fixture
def sample_category_id() -> UUID:
    """Sample category UUID for testing."""
    return uuid4()


@pytest.fixture
def sample_category(sample_category_id: UUID) -> Category:
    """Sample category entity for testing."""
    return Category(
        id=sample_category_id,
        name="Electronics",
        description="Electronic devices",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )


@pytest.fixture
def sample_category_data() -> dict:
    """Sample category data for testing."""
    return {
        "name": "Electronics",
        "description": "Electronic devices and accessories",
    }


# Product Fixtures
@pytest.fixture
def sample_product_id() -> UUID:
    """Sample product UUID for testing."""
    return uuid4()


@pytest.fixture
def sample_product(sample_product_id: UUID, sample_category_id: UUID) -> Product:
    """Sample product entity for testing."""
    return Product(
        id=sample_product_id,
        name="iPhone 15",
        category_id=sample_category_id,
        description="Latest iPhone model",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )


@pytest.fixture
def sample_product_data(sample_category_id: UUID) -> dict:
    """Sample product data for testing."""
    return {
        "name": "iPhone 15",
        "category_id": sample_category_id,
        "description": "Latest iPhone model",
    }


# SKU Fixtures
@pytest.fixture
def sample_sku_id() -> UUID:
    """Sample SKU UUID for testing."""
    return uuid4()


@pytest.fixture
def sample_sku(sample_sku_id: UUID, sample_product_id: UUID) -> SKU:
    """Sample SKU entity for testing."""
    return SKU(
        id=sample_sku_id,
        sku_code="IPHONE15-128GB-BLACK",
        product_id=sample_product_id,
        price=Decimal("999.99"),
        stock_quantity=50,
        reorder_level=10,
        size="128GB",
        color="Black",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )


@pytest.fixture
def sample_sku_data(sample_product_id: UUID) -> dict:
    """Sample SKU data for testing."""
    return {
        "sku_code": "IPHONE15-128GB-BLACK",
        "product_id": sample_product_id,
        "price": Decimal("999.99"),
        "stock_quantity": 50,
        "reorder_level": 10,
        "size": "128GB",
        "color": "Black",
    }

