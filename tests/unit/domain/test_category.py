"""
Unit tests for Category domain entity.

Tests business logic and validation in the Category entity.
No mocks needed - pure Python class.
"""

import pytest
from datetime import datetime
from uuid import uuid4

from src.domain.entities.category import Category


class TestCategoryCreate:
    """Tests for Category.create() factory method."""
    
    def test_create_with_valid_name_and_description(self):
        """Test creating category with valid name and description."""
        category = Category.create(
            name="Electronics",
            description="Electronic devices and accessories",
        )
        
        assert category.name == "Electronics"
        assert category.description == "Electronic devices and accessories"
        assert category.id is not None
        assert category.created_at is not None
        assert category.updated_at is not None
        assert category.deleted_at is None
    
    def test_create_with_valid_name_no_description(self):
        """Test creating category with valid name, no description."""
        category = Category.create(name="Electronics")
        
        assert category.name == "Electronics"
        assert category.description is None
        assert category.id is not None
    
    def test_create_with_valid_name_empty_description(self):
        """Test creating category with empty description (becomes None)."""
        category = Category.create(name="Electronics", description="")
        
        assert category.name == "Electronics"
        assert category.description is None
    
    def test_create_trims_whitespace_from_name(self):
        """Test that name is trimmed of whitespace."""
        category = Category.create(name="  Electronics  ")
        
        assert category.name == "Electronics"
    
    def test_create_with_empty_name_raises_error(self):
        """Test that empty name raises ValueError."""
        with pytest.raises(ValueError, match="Category name cannot be empty"):
            Category.create(name="")
    
    def test_create_with_whitespace_only_name_raises_error(self):
        """Test that whitespace-only name raises ValueError."""
        with pytest.raises(ValueError, match="Category name cannot be empty"):
            Category.create(name="   ")
    
    def test_create_with_name_exceeding_255_chars_raises_error(self):
        """Test that name exceeding 255 characters raises ValueError."""
        long_name = "a" * 256
        with pytest.raises(ValueError, match="Category name cannot exceed 255 characters"):
            Category.create(name=long_name)
    
    def test_create_with_description_exceeding_1000_chars_raises_error(self):
        """Test that description exceeding 1000 characters raises ValueError."""
        long_description = "a" * 1001
        with pytest.raises(ValueError, match="Category description cannot exceed 1000 characters"):
            Category.create(name="Electronics", description=long_description)


class TestCategoryUpdate:
    """Tests for Category.update() method."""
    
    def test_update_name_only(self, sample_category):
        """Test updating category name only."""
        original_updated_at = sample_category.updated_at
        
        sample_category.update(name="Electronics & Gadgets")
        
        assert sample_category.name == "Electronics & Gadgets"
        assert sample_category.updated_at > original_updated_at
    
    def test_update_description_only(self, sample_category):
        """Test updating category description only."""
        original_updated_at = sample_category.updated_at
        
        sample_category.update(name=sample_category.name, description="Updated description")
        
        assert sample_category.description == "Updated description"
        assert sample_category.updated_at > original_updated_at
    
    def test_update_both_name_and_description(self, sample_category):
        """Test updating both name and description."""
        sample_category.update(
            name="Electronics & Gadgets",
            description="Updated description",
        )
        
        assert sample_category.name == "Electronics & Gadgets"
        assert sample_category.description == "Updated description"
    
    def test_update_with_none_description_clears_description(self, sample_category):
        """Test that updating with None description clears it."""
        sample_category.description = "Some description"
        sample_category.update(name=sample_category.name, description=None)
        
        assert sample_category.description is None
    
    def test_update_with_empty_name_raises_error(self, sample_category):
        """Test that updating with empty name raises ValueError."""
        with pytest.raises(ValueError, match="Category name cannot be empty"):
            sample_category.update(name="")
    
    def test_update_with_name_exceeding_255_chars_raises_error(self, sample_category):
        """Test that updating with name exceeding 255 chars raises ValueError."""
        long_name = "a" * 256
        with pytest.raises(ValueError, match="Category name cannot exceed 255 characters"):
            sample_category.update(name=long_name)
    
    def test_update_trims_whitespace_from_name(self, sample_category):
        """Test that name is trimmed during update."""
        sample_category.update(name="  Electronics  ")
        
        assert sample_category.name == "Electronics"


class TestCategorySoftDelete:
    """Tests for Category soft delete functionality."""
    
    def test_soft_delete_sets_deleted_at(self, sample_category):
        """Test that soft delete sets deleted_at timestamp."""
        assert sample_category.deleted_at is None
        
        sample_category.soft_delete()
        
        assert sample_category.deleted_at is not None
        assert isinstance(sample_category.deleted_at, datetime)
    
    def test_soft_delete_updates_updated_at(self, sample_category):
        """Test that soft delete updates updated_at timestamp."""
        original_updated_at = sample_category.updated_at
        
        sample_category.soft_delete()
        
        assert sample_category.updated_at > original_updated_at
    
    def test_soft_delete_is_idempotent(self, sample_category):
        """Test that multiple soft deletes don't change deleted_at."""
        sample_category.soft_delete()
        first_deleted_at = sample_category.deleted_at
        
        sample_category.soft_delete()
        
        assert sample_category.deleted_at == first_deleted_at
    
    def test_restore_clears_deleted_at(self, sample_category):
        """Test that restore clears deleted_at timestamp."""
        sample_category.soft_delete()
        assert sample_category.deleted_at is not None
        
        sample_category.restore()
        
        assert sample_category.deleted_at is None
    
    def test_restore_updates_updated_at(self, sample_category):
        """Test that restore updates updated_at timestamp."""
        sample_category.soft_delete()
        deleted_updated_at = sample_category.updated_at
        
        sample_category.restore()
        
        assert sample_category.updated_at > deleted_updated_at
    
    def test_is_deleted_returns_true_when_deleted(self, sample_category):
        """Test that is_deleted() returns True when deleted."""
        assert sample_category.is_deleted() is False
        
        sample_category.soft_delete()
        
        assert sample_category.is_deleted() is True
    
    def test_is_deleted_returns_false_when_not_deleted(self, sample_category):
        """Test that is_deleted() returns False when not deleted."""
        assert sample_category.is_deleted() is False


class TestCategoryEquality:
    """Tests for Category equality and hashing."""
    
    def test_two_categories_with_same_id_are_equal(self, sample_category_id):
        """Test that two categories with same ID are equal."""
        category1 = Category(
            id=sample_category_id,
            name="Electronics",
        )
        category2 = Category(
            id=sample_category_id,
            name="Different Name",
        )
        
        assert category1 == category2
        assert hash(category1) == hash(category2)
    
    def test_two_categories_with_different_ids_are_not_equal(self):
        """Test that two categories with different IDs are not equal."""
        category1 = Category.create(name="Electronics")
        category2 = Category.create(name="Electronics")
        
        assert category1 != category2
        assert hash(category1) != hash(category2)
    
    def test_category_equals_itself(self, sample_category):
        """Test that category equals itself."""
        assert sample_category == sample_category
    
    def test_category_not_equal_to_other_type(self, sample_category):
        """Test that category is not equal to other types."""
        assert sample_category != "not a category"
        assert sample_category != 123
        assert sample_category != None

