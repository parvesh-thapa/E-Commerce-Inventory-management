"""
Unit tests for CategoryService.

Tests business logic orchestration in the service layer.
Mocks repository interfaces.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from src.application.services.category_service import CategoryService
from src.domain.entities.category import Category
from src.domain.exceptions import (
    CategoryNotFoundException,
    DuplicateCategoryNameException,
)


@pytest.fixture
def mock_category_repository():
    """Mock category repository for testing."""
    return AsyncMock()


@pytest.fixture
def category_service(mock_category_repository):
    """Category service instance with mocked repository."""
    return CategoryService(mock_category_repository)


class TestCategoryServiceCreate:
    """Tests for CategoryService.create_category()."""
    
    @pytest.mark.asyncio
    async def test_create_category_success(self, category_service, mock_category_repository):
        """Test successful category creation."""
        # Setup
        mock_category_repository.find_by_name.return_value = None
        created_category = Category.create(name="Electronics", description="Electronic devices")
        mock_category_repository.create.return_value = created_category
        
        # Execute
        result = await category_service.create_category(
            name="Electronics",
            description="Electronic devices",
        )
        
        # Verify
        assert result == created_category
        mock_category_repository.find_by_name.assert_called_once_with(
            "Electronics",
            include_deleted=False,
        )
        mock_category_repository.create.assert_called_once()
        created_entity = mock_category_repository.create.call_args[0][0]
        assert created_entity.name == "Electronics"
        assert created_entity.description == "Electronic devices"
    
    @pytest.mark.asyncio
    async def test_create_category_duplicate_name(self, category_service, mock_category_repository):
        """Test creating category with duplicate name raises exception."""
        # Setup
        existing_category = Category.create(name="Electronics")
        mock_category_repository.find_by_name.return_value = existing_category
        
        # Execute & Verify
        with pytest.raises(DuplicateCategoryNameException, match="Category with name 'Electronics' already exists"):
            await category_service.create_category(name="Electronics")
        
        # Verify repository.create() was not called
        mock_category_repository.create.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_create_category_invalid_name(self, category_service, mock_category_repository):
        """Test creating category with invalid name raises ValueError."""
        # Setup
        mock_category_repository.find_by_name.return_value = None
        
        # Execute & Verify
        with pytest.raises(ValueError, match="Category name cannot be empty"):
            await category_service.create_category(name="")
        
        # Verify repository.create() was not called
        mock_category_repository.create.assert_not_called()


class TestCategoryServiceGet:
    """Tests for CategoryService.get_category_by_id()."""
    
    @pytest.mark.asyncio
    async def test_get_category_by_id_success(self, category_service, mock_category_repository):
        """Test successfully retrieving category by ID."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        
        # Execute
        result = await category_service.get_category_by_id(category_id)
        
        # Verify
        assert result == category
        mock_category_repository.find_by_id.assert_called_once_with(
            category_id,
            include_deleted=False,
        )
    
    @pytest.mark.asyncio
    async def test_get_category_by_id_not_found(self, category_service, mock_category_repository):
        """Test retrieving non-existent category raises exception."""
        # Setup
        category_id = uuid4()
        mock_category_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException, match=f"Category with ID '{category_id}' not found"):
            await category_service.get_category_by_id(category_id)
    
    @pytest.mark.asyncio
    async def test_get_category_by_id_with_include_deleted(self, category_service, mock_category_repository):
        """Test retrieving category with include_deleted flag."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        
        # Execute
        result = await category_service.get_category_by_id(category_id, include_deleted=True)
        
        # Verify
        assert result == category
        mock_category_repository.find_by_id.assert_called_once_with(
            category_id,
            include_deleted=True,
        )


class TestCategoryServiceList:
    """Tests for CategoryService.list_categories()."""
    
    @pytest.mark.asyncio
    async def test_list_categories_success(self, category_service, mock_category_repository):
        """Test successfully listing all categories."""
        # Setup
        categories = [
            Category.create(name="Electronics"),
            Category.create(name="Clothing"),
        ]
        mock_category_repository.find_all.return_value = categories
        
        # Execute
        result = await category_service.list_categories()
        
        # Verify
        assert result == categories
        mock_category_repository.find_all.assert_called_once_with(include_deleted=False)
    
    @pytest.mark.asyncio
    async def test_list_categories_with_include_deleted(self, category_service, mock_category_repository):
        """Test listing categories with include_deleted flag."""
        # Setup
        categories = [Category.create(name="Electronics")]
        mock_category_repository.find_all.return_value = categories
        
        # Execute
        result = await category_service.list_categories(include_deleted=True)
        
        # Verify
        assert result == categories
        mock_category_repository.find_all.assert_called_once_with(include_deleted=True)


class TestCategoryServiceUpdate:
    """Tests for CategoryService.update_category()."""
    
    @pytest.mark.asyncio
    async def test_update_category_success(self, category_service, mock_category_repository):
        """Test successfully updating category."""
        # Setup
        category_id = uuid4()
        existing_category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = existing_category
        mock_category_repository.exists_by_name.return_value = False
        updated_category = Category.create(name="Electronics & Gadgets")
        mock_category_repository.update.return_value = updated_category
        
        # Execute
        result = await category_service.update_category(
            id=category_id,
            name="Electronics & Gadgets",
            description="Updated description",
        )
        
        # Verify
        assert result == updated_category
        mock_category_repository.find_by_id.assert_called_once_with(
            category_id,
            include_deleted=False,
        )
        mock_category_repository.exists_by_name.assert_called_once_with(
            "Electronics & Gadgets",
            exclude_id=category_id,
        )
        mock_category_repository.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_category_not_found(self, category_service, mock_category_repository):
        """Test updating non-existent category raises exception."""
        # Setup
        category_id = uuid4()
        mock_category_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException):
            await category_service.update_category(
                id=category_id,
                name="Electronics",
            )
        
        # Verify repository.update() was not called
        mock_category_repository.update.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_update_category_duplicate_name(self, category_service, mock_category_repository):
        """Test updating category with duplicate name raises exception."""
        # Setup
        category_id = uuid4()
        existing_category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = existing_category
        mock_category_repository.exists_by_name.return_value = True
        
        # Execute & Verify
        with pytest.raises(DuplicateCategoryNameException):
            await category_service.update_category(
                id=category_id,
                name="Electronics & Gadgets",
            )
        
        # Verify repository.update() was not called
        mock_category_repository.update.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_update_category_same_name_no_duplicate_check(self, category_service, mock_category_repository):
        """Test updating category with same name doesn't check for duplicates."""
        # Setup
        category_id = uuid4()
        existing_category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = existing_category
        updated_category = Category.create(name="Electronics")
        mock_category_repository.update.return_value = updated_category
        
        # Execute
        result = await category_service.update_category(
            id=category_id,
            name="Electronics",  # Same name
            description="Updated description",
        )
        
        # Verify
        assert result == updated_category
        # exists_by_name should not be called when name doesn't change
        mock_category_repository.exists_by_name.assert_not_called()


class TestCategoryServiceDelete:
    """Tests for CategoryService.delete_category()."""
    
    @pytest.mark.asyncio
    async def test_delete_category_success(self, category_service, mock_category_repository):
        """Test successfully deleting category."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        
        # Execute
        await category_service.delete_category(category_id)
        
        # Verify
        mock_category_repository.find_by_id.assert_called_once_with(
            category_id,
            include_deleted=False,
        )
        mock_category_repository.delete.assert_called_once()
        deleted_entity = mock_category_repository.delete.call_args[0][0]
        assert deleted_entity.is_deleted() is True
    
    @pytest.mark.asyncio
    async def test_delete_category_not_found(self, category_service, mock_category_repository):
        """Test deleting non-existent category raises exception."""
        # Setup
        category_id = uuid4()
        mock_category_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException):
            await category_service.delete_category(category_id)
        
        # Verify repository.delete() was not called
        mock_category_repository.delete.assert_not_called()

