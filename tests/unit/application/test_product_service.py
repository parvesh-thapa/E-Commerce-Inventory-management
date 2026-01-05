"""
Unit tests for ProductService.

Tests business logic orchestration in the service layer.
Mocks repository interfaces.
"""

import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from src.application.services.product_service import ProductService
from src.domain.entities.product import Product
from src.domain.entities.category import Category
from src.domain.exceptions import (
    CategoryNotFoundException,
    ProductNotFoundException,
    DuplicateProductNameException,
)


@pytest.fixture
def mock_product_repository():
    """Mock product repository for testing."""
    return AsyncMock()


@pytest.fixture
def mock_category_repository():
    """Mock category repository for testing."""
    return AsyncMock()


@pytest.fixture
def product_service(mock_product_repository, mock_category_repository):
    """Product service instance with mocked repositories."""
    return ProductService(mock_product_repository, mock_category_repository)


class TestProductServiceCreate:
    """Tests for ProductService.create_product()."""
    
    @pytest.mark.asyncio
    async def test_create_product_success(self, product_service, mock_product_repository, mock_category_repository):
        """Test successful product creation."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        mock_product_repository.find_by_name_and_category.return_value = None
        created_product = Product.create(
            name="iPhone 15",
            category_id=category_id,
            description="Latest iPhone",
        )
        mock_product_repository.create.return_value = created_product
        
        # Execute
        result = await product_service.create_product(
            name="iPhone 15",
            category_id=category_id,
            description="Latest iPhone",
        )
        
        # Verify
        assert result == created_product
        mock_category_repository.find_by_id.assert_called_once_with(
            category_id,
            include_deleted=False,
        )
        mock_product_repository.find_by_name_and_category.assert_called_once_with(
            "iPhone 15",
            category_id,
            include_deleted=False,
        )
        mock_product_repository.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_product_category_not_found(self, product_service, mock_category_repository):
        """Test creating product with non-existent category raises exception."""
        # Setup
        category_id = uuid4()
        mock_category_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException, match=f"Category with ID '{category_id}' not found"):
            await product_service.create_product(
                name="iPhone 15",
                category_id=category_id,
            )
    
    @pytest.mark.asyncio
    async def test_create_product_duplicate_name(self, product_service, mock_product_repository, mock_category_repository):
        """Test creating product with duplicate name in category raises exception."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        existing_product = Product.create(name="iPhone 15", category_id=category_id)
        mock_product_repository.find_by_name_and_category.return_value = existing_product
        
        # Execute & Verify
        with pytest.raises(DuplicateProductNameException):
            await product_service.create_product(
                name="iPhone 15",
                category_id=category_id,
            )
        
        # Verify repository.create() was not called
        mock_product_repository.create.assert_not_called()


class TestProductServiceList:
    """Tests for ProductService.list_products()."""
    
    @pytest.mark.asyncio
    async def test_list_products_success_no_filters(self, product_service, mock_product_repository):
        """Test listing products with no filters."""
        # Setup
        products = [
            Product.create(name="iPhone 15", category_id=uuid4()),
            Product.create(name="Samsung Galaxy", category_id=uuid4()),
        ]
        mock_product_repository.find_all.return_value = (products, 2)
        
        # Execute
        result = await product_service.list_products()
        
        # Verify
        assert result["data"] == products
        assert result["pagination"]["total_items"] == 2
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["page_size"] == 20
        mock_product_repository.find_all.assert_called_once_with(
            category_id=None,
            search=None,
            include_deleted=False,
            page=1,
            page_size=20,
        )
    
    @pytest.mark.asyncio
    async def test_list_products_with_category_filter(self, product_service, mock_product_repository, mock_category_repository):
        """Test listing products with category filter."""
        # Setup
        category_id = uuid4()
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        products = [Product.create(name="iPhone 15", category_id=category_id)]
        mock_product_repository.find_all.return_value = (products, 1)
        
        # Execute
        result = await product_service.list_products(category_id=category_id)
        
        # Verify
        assert result["data"] == products
        mock_category_repository.find_by_id.assert_called_once_with(
            category_id,
            include_deleted=False,
        )
        mock_product_repository.find_all.assert_called_once_with(
            category_id=category_id,
            search=None,
            include_deleted=False,
            page=1,
            page_size=20,
        )
    
    @pytest.mark.asyncio
    async def test_list_products_category_not_found(self, product_service, mock_category_repository):
        """Test listing products with invalid category raises exception."""
        # Setup
        category_id = uuid4()
        mock_category_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException):
            await product_service.list_products(category_id=category_id)
    
    @pytest.mark.asyncio
    async def test_list_products_with_search(self, product_service, mock_product_repository):
        """Test listing products with search term."""
        # Setup
        products = [Product.create(name="iPhone 15", category_id=uuid4())]
        mock_product_repository.find_all.return_value = (products, 1)
        
        # Execute
        result = await product_service.list_products(search="iPhone")
        
        # Verify
        assert result["data"] == products
        mock_product_repository.find_all.assert_called_once_with(
            category_id=None,
            search="iPhone",
            include_deleted=False,
            page=1,
            page_size=20,
        )
    
    @pytest.mark.asyncio
    async def test_list_products_with_pagination(self, product_service, mock_product_repository):
        """Test listing products with pagination."""
        # Setup
        products = [Product.create(name="iPhone 15", category_id=uuid4())]
        mock_product_repository.find_all.return_value = (products, 50)
        
        # Execute
        result = await product_service.list_products(page=2, page_size=10)
        
        # Verify
        assert result["pagination"]["page"] == 2
        assert result["pagination"]["page_size"] == 10
        assert result["pagination"]["total_items"] == 50
        assert result["pagination"]["total_pages"] == 5
        assert result["pagination"]["has_next"] is True
        assert result["pagination"]["has_previous"] is True
        mock_product_repository.find_all.assert_called_once_with(
            category_id=None,
            search=None,
            include_deleted=False,
            page=2,
            page_size=10,
        )


class TestProductServiceUpdate:
    """Tests for ProductService.update_product()."""
    
    @pytest.mark.asyncio
    async def test_update_product_success(self, product_service, mock_product_repository, mock_category_repository):
        """Test successfully updating product."""
        # Setup
        product_id = uuid4()
        category_id = uuid4()
        existing_product = Product.create(name="iPhone 15", category_id=category_id)
        mock_product_repository.find_by_id.return_value = existing_product
        category = Category.create(name="Electronics")
        mock_category_repository.find_by_id.return_value = category
        mock_product_repository.exists_by_name_and_category.return_value = False
        updated_product = Product.create(name="iPhone 15 Pro", category_id=category_id)
        mock_product_repository.update.return_value = updated_product
        
        # Execute
        result = await product_service.update_product(
            id=product_id,
            name="iPhone 15 Pro",
            category_id=category_id,
            description="Updated description",
        )
        
        # Verify
        assert result == updated_product
        mock_product_repository.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_product_not_found(self, product_service, mock_product_repository):
        """Test updating non-existent product raises exception."""
        # Setup
        product_id = uuid4()
        mock_product_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(ProductNotFoundException):
            await product_service.update_product(
                id=product_id,
                name="iPhone 15",
                category_id=uuid4(),
            )
    
    @pytest.mark.asyncio
    async def test_update_product_category_not_found(self, product_service, mock_product_repository, mock_category_repository):
        """Test updating product with non-existent category raises exception."""
        # Setup
        product_id = uuid4()
        category_id = uuid4()
        existing_product = Product.create(name="iPhone 15", category_id=uuid4())
        mock_product_repository.find_by_id.return_value = existing_product
        mock_category_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(CategoryNotFoundException):
            await product_service.update_product(
                id=product_id,
                name="iPhone 15",
                category_id=category_id,
            )


class TestProductServiceDelete:
    """Tests for ProductService.delete_product()."""
    
    @pytest.mark.asyncio
    async def test_delete_product_success(self, product_service, mock_product_repository):
        """Test successfully deleting product."""
        # Setup
        product_id = uuid4()
        product = Product.create(name="iPhone 15", category_id=uuid4())
        mock_product_repository.find_by_id.return_value = product
        
        # Execute
        await product_service.delete_product(product_id)
        
        # Verify
        mock_product_repository.delete.assert_called_once()
        deleted_entity = mock_product_repository.delete.call_args[0][0]
        assert deleted_entity.is_deleted() is True
    
    @pytest.mark.asyncio
    async def test_delete_product_not_found(self, product_service, mock_product_repository):
        """Test deleting non-existent product raises exception."""
        # Setup
        product_id = uuid4()
        mock_product_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(ProductNotFoundException):
            await product_service.delete_product(product_id)

