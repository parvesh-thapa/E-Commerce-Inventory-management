"""
Unit tests for ProductController.

Tests HTTP request/response handling in the controller layer.
Mocks service layer.
"""

import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from src.api.v1.controllers.product_controller import ProductController
from src.api.v1.schemas.product import ProductCreateRequest, ProductUpdateRequest
from src.domain.entities.product import Product
from src.domain.exceptions import ProductNotFoundException


@pytest.fixture
def mock_product_service():
    """Mock product service for testing."""
    return AsyncMock()


@pytest.fixture
def product_controller(mock_product_service):
    """Product controller instance with mocked service."""
    return ProductController(mock_product_service)


class TestProductControllerCreate:
    """Tests for ProductController.create_product()."""
    
    @pytest.mark.asyncio
    async def test_create_product_success(self, product_controller, mock_product_service):
        """Test successful product creation."""
        # Setup
        request = ProductCreateRequest(
            name="iPhone 15",
            category_id=uuid4(),
            description="Latest iPhone",
        )
        created_product = Product.create(
            name="iPhone 15",
            category_id=request.category_id,
            description="Latest iPhone",
        )
        mock_product_service.create_product.return_value = created_product
        
        # Execute
        result = await product_controller.create_product(request)
        
        # Verify
        assert result.name == "iPhone 15"
        assert result.category_id == request.category_id
        mock_product_service.create_product.assert_called_once_with(
            name="iPhone 15",
            category_id=request.category_id,
            description="Latest iPhone",
        )


class TestProductControllerList:
    """Tests for ProductController.list_products()."""
    
    @pytest.mark.asyncio
    async def test_list_products_success(self, product_controller, mock_product_service):
        """Test successfully listing products."""
        # Setup
        products = [
            Product.create(name="iPhone 15", category_id=uuid4()),
            Product.create(name="Samsung Galaxy", category_id=uuid4()),
        ]
        mock_product_service.list_products.return_value = {
            "data": products,
            "pagination": {
                "page": 1,
                "page_size": 20,
                "total_items": 2,
                "total_pages": 1,
                "has_next": False,
                "has_previous": False,
            },
        }
        
        # Execute
        result = await product_controller.list_products()
        
        # Verify
        assert len(result["data"]) == 2
        assert result["pagination"]["total_items"] == 2
        mock_product_service.list_products.assert_called_once_with(
            category_id=None,
            search=None,
            page=1,
            page_size=20,
            include_deleted=False,
        )
    
    @pytest.mark.asyncio
    async def test_list_products_with_filters(self, product_controller, mock_product_service):
        """Test listing products with filters."""
        # Setup
        category_id = uuid4()
        products = [Product.create(name="iPhone 15", category_id=category_id)]
        mock_product_service.list_products.return_value = {
            "data": products,
            "pagination": {
                "page": 1,
                "page_size": 20,
                "total_items": 1,
                "total_pages": 1,
                "has_next": False,
                "has_previous": False,
            },
        }
        
        # Execute
        result = await product_controller.list_products(
            category_id=category_id,
            search="iPhone",
            page=1,
            page_size=10,
        )
        
        # Verify
        assert len(result["data"]) == 1
        mock_product_service.list_products.assert_called_once_with(
            category_id=category_id,
            search="iPhone",
            page=1,
            page_size=10,
            include_deleted=False,
        )


class TestProductControllerGet:
    """Tests for ProductController.get_product()."""
    
    @pytest.mark.asyncio
    async def test_get_product_success(self, product_controller, mock_product_service):
        """Test successfully retrieving product."""
        # Setup
        product_id = uuid4()
        product = Product.create(name="iPhone 15", category_id=uuid4())
        mock_product_service.get_product_by_id.return_value = product
        
        # Execute
        result = await product_controller.get_product(product_id)
        
        # Verify
        assert result.name == "iPhone 15"
        mock_product_service.get_product_by_id.assert_called_once_with(
            product_id,
            include_deleted=False,
        )


class TestProductControllerUpdate:
    """Tests for ProductController.update_product()."""
    
    @pytest.mark.asyncio
    async def test_update_product_success(self, product_controller, mock_product_service):
        """Test successfully updating product."""
        # Setup
        product_id = uuid4()
        category_id = uuid4()
        request = ProductUpdateRequest(
            name="iPhone 15 Pro",
            category_id=category_id,
            description="Updated description",
        )
        updated_product = Product.create(
            name="iPhone 15 Pro",
            category_id=category_id,
            description="Updated description",
        )
        mock_product_service.update_product.return_value = updated_product
        
        # Execute
        result = await product_controller.update_product(product_id, request)
        
        # Verify
        assert result.name == "iPhone 15 Pro"
        mock_product_service.update_product.assert_called_once_with(
            id=product_id,
            name="iPhone 15 Pro",
            category_id=category_id,
            description="Updated description",
        )


class TestProductControllerDelete:
    """Tests for ProductController.delete_product()."""
    
    @pytest.mark.asyncio
    async def test_delete_product_success(self, product_controller, mock_product_service):
        """Test successfully deleting product."""
        # Setup
        product_id = uuid4()
        
        # Execute
        result = await product_controller.delete_product(product_id)
        
        # Verify
        assert result.status_code == 204
        mock_product_service.delete_product.assert_called_once_with(product_id)

