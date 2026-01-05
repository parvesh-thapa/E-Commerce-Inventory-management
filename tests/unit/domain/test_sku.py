"""
Unit tests for SKU domain entity.

Tests business logic and validation in the SKU entity.
No mocks needed - pure Python class.
"""

import pytest
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from src.domain.entities.sku import SKU


class TestSKUCreate:
    """Tests for SKU.create() factory method."""
    
    def test_create_with_valid_data(self, sample_product_id):
        """Test creating SKU with valid data."""
        sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=sample_product_id,
            price=Decimal("999.99"),
            stock_quantity=50,
            reorder_level=10,
            size="128GB",
            color="Black",
        )
        
        assert sku.sku_code == "IPHONE15-128GB-BLACK"
        assert sku.product_id == sample_product_id
        assert sku.price == Decimal("999.99")
        assert sku.stock_quantity == 50
        assert sku.reorder_level == 10
        assert sku.size == "128GB"
        assert sku.color == "Black"
        assert sku.id is not None
        assert sku.created_at is not None
        assert sku.updated_at is not None
        assert sku.deleted_at is None
    
    def test_create_with_minimal_data(self, sample_product_id):
        """Test creating SKU with minimal required data."""
        sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=sample_product_id,
            price=Decimal("999.99"),
        )
        
        assert sku.sku_code == "IPHONE15-128GB-BLACK"
        assert sku.price == Decimal("999.99")
        assert sku.stock_quantity == 0  # Default
        assert sku.reorder_level == 0  # Default
        assert sku.size is None
        assert sku.color is None
    
    def test_create_trims_whitespace_from_sku_code(self, sample_product_id):
        """Test that SKU code is trimmed of whitespace."""
        sku = SKU.create(
            sku_code="  IPHONE15-128GB-BLACK  ",
            product_id=sample_product_id,
            price=Decimal("999.99"),
        )
        
        assert sku.sku_code == "IPHONE15-128GB-BLACK"
    
    def test_create_with_empty_sku_code_raises_error(self, sample_product_id):
        """Test that empty SKU code raises ValueError."""
        with pytest.raises(ValueError, match="SKU code cannot be empty"):
            SKU.create(
                sku_code="",
                product_id=sample_product_id,
                price=Decimal("999.99"),
            )
    
    def test_create_with_whitespace_only_sku_code_raises_error(self, sample_product_id):
        """Test that whitespace-only SKU code raises ValueError."""
        with pytest.raises(ValueError, match="SKU code cannot be empty"):
            SKU.create(
                sku_code="   ",
                product_id=sample_product_id,
                price=Decimal("999.99"),
            )
    
    def test_create_with_sku_code_exceeding_100_chars_raises_error(self, sample_product_id):
        """Test that SKU code exceeding 100 characters raises ValueError."""
        long_code = "a" * 101
        with pytest.raises(ValueError, match="SKU code cannot exceed 100 characters"):
            SKU.create(
                sku_code=long_code,
                product_id=sample_product_id,
                price=Decimal("999.99"),
            )
    
    def test_create_with_none_product_id_raises_error(self):
        """Test that None product_id raises ValueError."""
        with pytest.raises(ValueError, match="SKU must belong to a product"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=None,
                price=Decimal("999.99"),
            )
    
    def test_create_with_zero_price_raises_error(self, sample_product_id):
        """Test that zero price raises ValueError."""
        with pytest.raises(ValueError, match="Price must be greater than 0"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("0"),
            )
    
    def test_create_with_negative_price_raises_error(self, sample_product_id):
        """Test that negative price raises ValueError."""
        with pytest.raises(ValueError, match="Price must be greater than 0"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("-10.00"),
            )
    
    def test_create_with_price_more_than_2_decimal_places_raises_error(self, sample_product_id):
        """Test that price with more than 2 decimal places raises ValueError."""
        with pytest.raises(ValueError, match="Price cannot have more than 2 decimal places"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("999.999"),
            )
    
    def test_create_with_negative_stock_quantity_raises_error(self, sample_product_id):
        """Test that negative stock quantity raises ValueError."""
        with pytest.raises(ValueError, match="Stock quantity cannot be negative"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("999.99"),
                stock_quantity=-10,
            )
    
    def test_create_with_zero_stock_quantity_is_valid(self, sample_product_id):
        """Test that zero stock quantity is valid."""
        sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=sample_product_id,
            price=Decimal("999.99"),
            stock_quantity=0,
        )
        
        assert sku.stock_quantity == 0
    
    def test_create_with_negative_reorder_level_raises_error(self, sample_product_id):
        """Test that negative reorder level raises ValueError."""
        with pytest.raises(ValueError, match="Reorder level cannot be negative"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("999.99"),
                reorder_level=-5,
            )
    
    def test_create_with_size_exceeding_50_chars_raises_error(self, sample_product_id):
        """Test that size exceeding 50 characters raises ValueError."""
        long_size = "a" * 51
        with pytest.raises(ValueError, match="Size cannot exceed 50 characters"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("999.99"),
                size=long_size,
            )
    
    def test_create_with_color_exceeding_50_chars_raises_error(self, sample_product_id):
        """Test that color exceeding 50 characters raises ValueError."""
        long_color = "a" * 51
        with pytest.raises(ValueError, match="Color cannot exceed 50 characters"):
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=sample_product_id,
                price=Decimal("999.99"),
                color=long_color,
            )


class TestSKUUpdate:
    """Tests for SKU.update() method."""
    
    def test_update_all_fields(self, sample_sku):
        """Test updating all SKU fields."""
        original_updated_at = sample_sku.updated_at
        
        sample_sku.update(
            sku_code="IPHONE15-256GB-BLACK",
            price=Decimal("1099.99"),
            stock_quantity=75,
            reorder_level=15,
            size="256GB",
            color="Space Black",
        )
        
        assert sample_sku.sku_code == "IPHONE15-256GB-BLACK"
        assert sample_sku.price == Decimal("1099.99")
        assert sample_sku.stock_quantity == 75
        assert sample_sku.reorder_level == 15
        assert sample_sku.size == "256GB"
        assert sample_sku.color == "Space Black"
        assert sample_sku.updated_at > original_updated_at
    
    def test_update_with_none_size_clears_size(self, sample_sku):
        """Test that updating with None size clears it."""
        sample_sku.size = "128GB"
        sample_sku.update(
            sku_code=sample_sku.sku_code,
            price=sample_sku.price,
            stock_quantity=sample_sku.stock_quantity,
            reorder_level=sample_sku.reorder_level,
            size=None,
        )
        
        assert sample_sku.size is None
    
    def test_update_with_none_color_clears_color(self, sample_sku):
        """Test that updating with None color clears it."""
        sample_sku.color = "Black"
        sample_sku.update(
            sku_code=sample_sku.sku_code,
            price=sample_sku.price,
            stock_quantity=sample_sku.stock_quantity,
            reorder_level=sample_sku.reorder_level,
            color=None,
        )
        
        assert sample_sku.color is None
    
    def test_update_with_empty_sku_code_raises_error(self, sample_sku):
        """Test that updating with empty SKU code raises ValueError."""
        with pytest.raises(ValueError, match="SKU code cannot be empty"):
            sample_sku.update(
                sku_code="",
                price=sample_sku.price,
                stock_quantity=sample_sku.stock_quantity,
                reorder_level=sample_sku.reorder_level,
            )
    
    def test_update_with_zero_price_raises_error(self, sample_sku):
        """Test that updating with zero price raises ValueError."""
        with pytest.raises(ValueError, match="Price must be greater than 0"):
            sample_sku.update(
                sku_code=sample_sku.sku_code,
                price=Decimal("0"),
                stock_quantity=sample_sku.stock_quantity,
                reorder_level=sample_sku.reorder_level,
            )
    
    def test_update_with_negative_stock_raises_error(self, sample_sku):
        """Test that updating with negative stock raises ValueError."""
        with pytest.raises(ValueError, match="Stock quantity cannot be negative"):
            sample_sku.update(
                sku_code=sample_sku.sku_code,
                price=sample_sku.price,
                stock_quantity=-10,
                reorder_level=sample_sku.reorder_level,
            )


class TestSKUUpdateStock:
    """Tests for SKU.update_stock() convenience method."""
    
    def test_update_stock_to_positive_value(self, sample_sku):
        """Test updating stock to positive value."""
        original_updated_at = sample_sku.updated_at
        
        sample_sku.update_stock(75)
        
        assert sample_sku.stock_quantity == 75
        assert sample_sku.updated_at > original_updated_at
    
    def test_update_stock_to_zero(self, sample_sku):
        """Test updating stock to zero."""
        sample_sku.update_stock(0)
        
        assert sample_sku.stock_quantity == 0
    
    def test_update_stock_does_not_change_other_fields(self, sample_sku):
        """Test that update_stock doesn't change other fields."""
        original_price = sample_sku.price
        original_sku_code = sample_sku.sku_code
        
        sample_sku.update_stock(100)
        
        assert sample_sku.price == original_price
        assert sample_sku.sku_code == original_sku_code
    
    def test_update_stock_with_negative_value_raises_error(self, sample_sku):
        """Test that updating stock with negative value raises ValueError."""
        with pytest.raises(ValueError, match="Stock quantity cannot be negative"):
            sample_sku.update_stock(-10)


class TestSKUSoftDelete:
    """Tests for SKU soft delete functionality."""
    
    def test_soft_delete_sets_deleted_at(self, sample_sku):
        """Test that soft delete sets deleted_at timestamp."""
        assert sample_sku.deleted_at is None
        
        sample_sku.soft_delete()
        
        assert sample_sku.deleted_at is not None
    
    def test_soft_delete_updates_updated_at(self, sample_sku):
        """Test that soft delete updates updated_at timestamp."""
        original_updated_at = sample_sku.updated_at
        
        sample_sku.soft_delete()
        
        assert sample_sku.updated_at > original_updated_at
    
    def test_restore_clears_deleted_at(self, sample_sku):
        """Test that restore clears deleted_at timestamp."""
        sample_sku.soft_delete()
        assert sample_sku.deleted_at is not None
        
        sample_sku.restore()
        
        assert sample_sku.deleted_at is None
    
    def test_is_deleted_returns_true_when_deleted(self, sample_sku):
        """Test that is_deleted() returns True when deleted."""
        assert sample_sku.is_deleted() is False
        
        sample_sku.soft_delete()
        
        assert sample_sku.is_deleted() is True


class TestSKUEquality:
    """Tests for SKU equality and hashing."""
    
    def test_two_skus_with_same_id_are_equal(self, sample_sku_id, sample_product_id):
        """Test that two SKUs with same ID are equal."""
        sku1 = SKU(
            id=sample_sku_id,
            sku_code="IPHONE15-128GB-BLACK",
            product_id=sample_product_id,
            price=Decimal("999.99"),
        )
        sku2 = SKU(
            id=sample_sku_id,
            sku_code="DIFFERENT-CODE",
            product_id=sample_product_id,
            price=Decimal("1099.99"),
        )
        
        assert sku1 == sku2
        assert hash(sku1) == hash(sku2)
    
    def test_two_skus_with_different_ids_are_not_equal(self, sample_product_id):
        """Test that two SKUs with different IDs are not equal."""
        sku1 = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=sample_product_id,
            price=Decimal("999.99"),
        )
        sku2 = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=sample_product_id,
            price=Decimal("999.99"),
        )
        
        assert sku1 != sku2
        assert hash(sku1) != hash(sku2)

