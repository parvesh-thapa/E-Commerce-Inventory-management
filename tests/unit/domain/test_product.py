"""
Unit tests for Product domain entity.

Tests business logic and validation in the Product entity.
No mocks needed - pure Python class.
"""

import pytest
from datetime import datetime
from uuid import uuid4

from src.domain.entities.product import Product


class TestProductCreate:
    """Tests for Product.create() factory method."""
    
    def test_create_with_valid_data(self, sample_category_id):
        """Test creating product with valid name, category_id, and description."""
        product = Product.create(
            name="iPhone 15",
            category_id=sample_category_id,
            description="Latest iPhone model",
        )
        
        assert product.name == "iPhone 15"
        assert product.category_id == sample_category_id
        assert product.description == "Latest iPhone model"
        assert product.id is not None
        assert product.created_at is not None
        assert product.updated_at is not None
        assert product.deleted_at is None
    
    def test_create_with_valid_data_no_description(self, sample_category_id):
        """Test creating product with valid name and category_id, no description."""
        product = Product.create(
            name="iPhone 15",
            category_id=sample_category_id,
        )
        
        assert product.name == "iPhone 15"
        assert product.category_id == sample_category_id
        assert product.description is None
    
    def test_create_trims_whitespace_from_name(self, sample_category_id):
        """Test that name is trimmed of whitespace."""
        product = Product.create(
            name="  iPhone 15  ",
            category_id=sample_category_id,
        )
        
        assert product.name == "iPhone 15"
    
    def test_create_with_empty_name_raises_error(self, sample_category_id):
        """Test that empty name raises ValueError."""
        with pytest.raises(ValueError, match="Product name cannot be empty"):
            Product.create(name="", category_id=sample_category_id)
    
    def test_create_with_whitespace_only_name_raises_error(self, sample_category_id):
        """Test that whitespace-only name raises ValueError."""
        with pytest.raises(ValueError, match="Product name cannot be empty"):
            Product.create(name="   ", category_id=sample_category_id)
    
    def test_create_with_name_exceeding_255_chars_raises_error(self, sample_category_id):
        """Test that name exceeding 255 characters raises ValueError."""
        long_name = "a" * 256
        with pytest.raises(ValueError, match="Product name cannot exceed 255 characters"):
            Product.create(name=long_name, category_id=sample_category_id)
    
    def test_create_with_none_category_id_raises_error(self):
        """Test that None category_id raises ValueError."""
        with pytest.raises(ValueError, match="Product must belong to a category"):
            Product.create(name="iPhone 15", category_id=None)
    
    def test_create_with_description_exceeding_2000_chars_raises_error(self, sample_category_id):
        """Test that description exceeding 2000 characters raises ValueError."""
        long_description = "a" * 2001
        with pytest.raises(ValueError, match="Product description cannot exceed 2000 characters"):
            Product.create(
                name="iPhone 15",
                category_id=sample_category_id,
                description=long_description,
            )


class TestProductUpdate:
    """Tests for Product.update() method."""
    
    def test_update_name_only(self, sample_product, sample_category_id):
        """Test updating product name only."""
        original_updated_at = sample_product.updated_at
        
        sample_product.update(
            name="iPhone 15 Pro",
            category_id=sample_category_id,
        )
        
        assert sample_product.name == "iPhone 15 Pro"
        assert sample_product.updated_at > original_updated_at
    
    def test_update_category_id(self, sample_product):
        """Test updating product category_id."""
        new_category_id = uuid4()
        
        sample_product.update(
            name=sample_product.name,
            category_id=new_category_id,
        )
        
        assert sample_product.category_id == new_category_id
    
    def test_update_description(self, sample_product, sample_category_id):
        """Test updating product description."""
        sample_product.update(
            name=sample_product.name,
            category_id=sample_category_id,
            description="Updated description",
        )
        
        assert sample_product.description == "Updated description"
    
    def test_update_all_fields(self, sample_product):
        """Test updating all product fields."""
        new_category_id = uuid4()
        
        sample_product.update(
            name="iPhone 15 Pro Max",
            category_id=new_category_id,
            description="Updated description",
        )
        
        assert sample_product.name == "iPhone 15 Pro Max"
        assert sample_product.category_id == new_category_id
        assert sample_product.description == "Updated description"
    
    def test_update_with_none_description_clears_description(self, sample_product, sample_category_id):
        """Test that updating with None description clears it."""
        sample_product.description = "Some description"
        sample_product.update(
            name=sample_product.name,
            category_id=sample_category_id,
            description=None,
        )
        
        assert sample_product.description is None
    
    def test_update_with_empty_name_raises_error(self, sample_product, sample_category_id):
        """Test that updating with empty name raises ValueError."""
        with pytest.raises(ValueError, match="Product name cannot be empty"):
            sample_product.update(name="", category_id=sample_category_id)
    
    def test_update_with_name_exceeding_255_chars_raises_error(self, sample_product, sample_category_id):
        """Test that updating with name exceeding 255 chars raises ValueError."""
        long_name = "a" * 256
        with pytest.raises(ValueError, match="Product name cannot exceed 255 characters"):
            sample_product.update(name=long_name, category_id=sample_category_id)
    
    def test_update_with_none_category_id_raises_error(self, sample_product):
        """Test that updating with None category_id raises ValueError."""
        with pytest.raises(ValueError, match="Product must belong to a category"):
            sample_product.update(name=sample_product.name, category_id=None)


class TestProductSoftDelete:
    """Tests for Product soft delete functionality."""
    
    def test_soft_delete_sets_deleted_at(self, sample_product):
        """Test that soft delete sets deleted_at timestamp."""
        assert sample_product.deleted_at is None
        
        sample_product.soft_delete()
        
        assert sample_product.deleted_at is not None
        assert isinstance(sample_product.deleted_at, datetime)
    
    def test_soft_delete_updates_updated_at(self, sample_product):
        """Test that soft delete updates updated_at timestamp."""
        original_updated_at = sample_product.updated_at
        
        sample_product.soft_delete()
        
        assert sample_product.updated_at > original_updated_at
    
    def test_restore_clears_deleted_at(self, sample_product):
        """Test that restore clears deleted_at timestamp."""
        sample_product.soft_delete()
        assert sample_product.deleted_at is not None
        
        sample_product.restore()
        
        assert sample_product.deleted_at is None
    
    def test_is_deleted_returns_true_when_deleted(self, sample_product):
        """Test that is_deleted() returns True when deleted."""
        assert sample_product.is_deleted() is False
        
        sample_product.soft_delete()
        
        assert sample_product.is_deleted() is True


class TestProductEquality:
    """Tests for Product equality and hashing."""
    
    def test_two_products_with_same_id_are_equal(self, sample_product_id, sample_category_id):
        """Test that two products with same ID are equal."""
        product1 = Product(
            id=sample_product_id,
            name="iPhone 15",
            category_id=sample_category_id,
        )
        product2 = Product(
            id=sample_product_id,
            name="Different Name",
            category_id=sample_category_id,
        )
        
        assert product1 == product2
        assert hash(product1) == hash(product2)
    
    def test_two_products_with_different_ids_are_not_equal(self, sample_category_id):
        """Test that two products with different IDs are not equal."""
        product1 = Product.create(name="iPhone 15", category_id=sample_category_id)
        product2 = Product.create(name="iPhone 15", category_id=sample_category_id)
        
        assert product1 != product2
        assert hash(product1) != hash(product2)

