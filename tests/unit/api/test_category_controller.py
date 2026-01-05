"""
Unit tests for CategoryController.

Tests HTTP request/response handling in the controller layer.
Mocks service layer.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from src.api.v1.controllers.category_controller import CategoryController
from src.api.v1.schemas.category import CategoryCreateRequest, CategoryUpdateRequest
from src.domain.entities.category import Category
from src.domain.exceptions import (
    CategoryNotFoundException,
    DuplicateCategoryNameException,
)


@pytest.fixture
def mock_category_service():
    """Mock category service for testing."""
    return AsyncMock()


@pytest.fixture
def category_controller(mock_category_service):
    """Category controller instance with mocked service."""
    return CategoryController(mock_category_service)


class TestCategoryControllerCreate:
    """Tests for CategoryController.create_category()."""
    
    @pytest.mark.asyncio
    async def test_create_category_success(self, category_controller, mock_category_service):
        """Test successful category creation."""
        # Setup
        request = CategoryCreateRequest(name="Electronics", description="Electronic devices")
        created_category = Category.create(name="Electronics", description="Electronic devices")
        mock_category_service.create_category.return_value = created_category
        
        # Execute
        result = await category_controller.create_category(request)
        
        # Verify
        assert result.id == created_category.id
        assert result.name == "Electronics"
        assert result.description == "Electronic devices"
        mock_category_service.create_category.assert_called_once_with(
            name="Electronics",
            description="Electronic devices",
        )
    
    @pytest.mark.asyncio
    async def test_create_category_service_exception(self, category_controller, mock_category_service):
        """Test that service exceptions are propagated."""
        # Setup
        request = CategoryCreateRequest(name="Electronics")
        mock_category_service.create_category.side_effect = DuplicateCategoryNameException("Electronics")
        
        # Execute & Verify
        with pytest.raises(DuplicateCategoryNameException):
            await category_controller.create_category(request)


class TestCategoryControllerGet:
    """Tests for CategoryController.get_category()."""
    
    @pytest.mark.asyncio
    async def test_get_category_success(self, category_controller, mock_category_service):
        """Test successfully retrieving category."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_service.get_category_by_id.return_value = category
        
        # Execute
        result = await category_controller.get_category(category_id)
        
        # Verify
        assert result.id == category.id
        assert result.name == "Electronics"
        mock_category_service.get_category_by_id.assert_called_once_with(
            category_id,
            include_deleted=False,
        )
    
    @pytest.mark.asyncio
    async def test_get_category_with_include_deleted(self, category_controller, mock_category_service):
        """Test retrieving category with include_deleted flag."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_service.get_category_by_id.return_value = category
        
        # Execute
        result = await category_controller.get_category(category_id, include_deleted=True)
        
        # Verify
        assert result.id == category.id
        mock_category_service.get_category_by_id.assert_called_once_with(
            category_id,
            include_deleted=True,
        )


class TestCategoryControllerList:
    """Tests for CategoryController.list_categories()."""
    
    @pytest.mark.asyncio
    async def test_list_categories_success(self, category_controller, mock_category_service):
        """Test successfully listing categories."""
        # Setup
        categories = [
            Category.create(name="Electronics"),
            Category.create(name="Clothing"),
        ]
        mock_category_service.list_categories.return_value = categories
        
        # Execute
        result = await category_controller.list_categories()
        
        # Verify
        assert len(result) == 2
        assert result[0].name == "Electronics"
        assert result[1].name == "Clothing"
        mock_category_service.list_categories.assert_called_once_with(include_deleted=False)


class TestCategoryControllerUpdate:
    """Tests for CategoryController.update_category()."""
    
    @pytest.mark.asyncio
    async def test_update_category_success(self, category_controller, mock_category_service):
        """Test successfully updating category."""
        # Setup
        category_id = uuid4()
        request = CategoryUpdateRequest(name="Electronics & Gadgets", description="Updated")
        updated_category = Category.create(name="Electronics & Gadgets", description="Updated")
        mock_category_service.update_category.return_value = updated_category
        
        # Execute
        result = await category_controller.update_category(category_id, request)
        
        # Verify
        assert result.name == "Electronics & Gadgets"
        assert result.description == "Updated"
        mock_category_service.update_category.assert_called_once_with(
            id=category_id,
            name="Electronics & Gadgets",
            description="Updated",
        )


class TestCategoryControllerDelete:
    """Tests for CategoryController.delete_category()."""
    
    @pytest.mark.asyncio
    async def test_delete_category_success(self, category_controller, mock_category_service):
        """Test successfully deleting category."""
        # Setup
        category_id = uuid4()
        
        # Execute
        result = await category_controller.delete_category(category_id)
        
        # Verify
        assert result.status_code == 204
        mock_category_service.delete_category.assert_called_once_with(category_id)
    
    @pytest.mark.asyncio
    async def test_delete_category_not_found(self, category_controller, mock_category_service):
        """Test deleting non-existent category raises exception."""
        # Setup
        category_id = uuid4()
        mock_category_service.delete_category.side_effect = CategoryNotFoundException(category_id)
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException):
            await category_controller.delete_category(category_id)

