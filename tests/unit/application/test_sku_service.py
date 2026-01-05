"""
Unit tests for SKUService.

Tests business logic orchestration in the service layer.
Mocks repository interfaces.
"""

import pytest
from unittest.mock import AsyncMock
from decimal import Decimal
from uuid import uuid4

from src.application.services.sku_service import SKUService
from src.domain.entities.sku import SKU
from src.domain.entities.product import Product
from src.domain.exceptions import (
    ProductNotFoundException,
    SKUNotFoundException,
    DuplicateSKUCodeException,
)


@pytest.fixture
def mock_sku_repository():
    """Mock SKU repository for testing."""
    return AsyncMock()


@pytest.fixture
def mock_product_repository():
    """Mock product repository for testing."""
    return AsyncMock()


@pytest.fixture
def sku_service(mock_sku_repository, mock_product_repository):
    """SKU service instance with mocked repositories."""
    return SKUService(mock_sku_repository, mock_product_repository)


class TestSKUServiceCreate:
    """Tests for SKUService.create_sku()."""
    
    @pytest.mark.asyncio
    async def test_create_sku_success(self, sku_service, mock_sku_repository, mock_product_repository):
        """Test successful SKU creation."""
        # Setup
        product_id = uuid4()
        product = Product.create(name="iPhone 15", category_id=uuid4())
        mock_product_repository.find_by_id.return_value = product
        mock_sku_repository.find_by_code.return_value = None
        created_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=product_id,
            price=Decimal("999.99"),
        )
        mock_sku_repository.create.return_value = created_sku
        
        # Execute
        result = await sku_service.create_sku(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=product_id,
            price=Decimal("999.99"),
            stock_quantity=50,
            reorder_level=10,
        )
        
        # Verify
        assert result == created_sku
        mock_product_repository.find_by_id.assert_called_once_with(
            product_id,
            include_deleted=False,
        )
        mock_sku_repository.find_by_code.assert_called_once_with(
            "IPHONE15-128GB-BLACK",
            include_deleted=False,
        )
        mock_sku_repository.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_sku_product_not_found(self, sku_service, mock_product_repository):
        """Test creating SKU with non-existent product raises exception."""
        # Setup
        product_id = uuid4()
        mock_product_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(ProductNotFoundException, match=f"Product with ID '{product_id}' not found"):
            await sku_service.create_sku(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=product_id,
                price=Decimal("999.99"),
            )
    
    @pytest.mark.asyncio
    async def test_create_sku_duplicate_code(self, sku_service, mock_sku_repository, mock_product_repository):
        """Test creating SKU with duplicate code raises exception."""
        # Setup
        product_id = uuid4()
        product = Product.create(name="iPhone 15", category_id=uuid4())
        mock_product_repository.find_by_id.return_value = product
        existing_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
        )
        mock_sku_repository.find_by_code.return_value = existing_sku
        
        # Execute & Verify
        with pytest.raises(DuplicateSKUCodeException, match="SKU with code 'IPHONE15-128GB-BLACK' already exists"):
            await sku_service.create_sku(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=product_id,
                price=Decimal("999.99"),
            )
        
        # Verify repository.create() was not called
        mock_sku_repository.create.assert_not_called()


class TestSKUServiceList:
    """Tests for SKUService.list_skus_by_product()."""
    
    @pytest.mark.asyncio
    async def test_list_skus_by_product_success(self, sku_service, mock_sku_repository, mock_product_repository):
        """Test successfully listing SKUs for a product."""
        # Setup
        product_id = uuid4()
        product = Product.create(name="iPhone 15", category_id=uuid4())
        mock_product_repository.find_by_id.return_value = product
        skus = [
            SKU.create(
                sku_code="IPHONE15-128GB-BLACK",
                product_id=product_id,
                price=Decimal("999.99"),
            ),
            SKU.create(
                sku_code="IPHONE15-256GB-BLACK",
                product_id=product_id,
                price=Decimal("1099.99"),
            ),
        ]
        mock_sku_repository.find_by_product.return_value = skus
        
        # Execute
        result = await sku_service.list_skus_by_product(product_id)
        
        # Verify
        assert result == skus
        mock_product_repository.find_by_id.assert_called_once_with(
            product_id,
            include_deleted=False,
        )
        mock_sku_repository.find_by_product.assert_called_once_with(
            product_id,
            include_deleted=False,
        )
    
    @pytest.mark.asyncio
    async def test_list_skus_by_product_not_found(self, sku_service, mock_product_repository):
        """Test listing SKUs for non-existent product raises exception."""
        # Setup
        product_id = uuid4()
        mock_product_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(ProductNotFoundException):
            await sku_service.list_skus_by_product(product_id)


class TestSKUServiceUpdate:
    """Tests for SKUService.update_sku()."""
    
    @pytest.mark.asyncio
    async def test_update_sku_success(self, sku_service, mock_sku_repository):
        """Test successfully updating SKU."""
        # Setup
        sku_id = uuid4()
        existing_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
        )
        mock_sku_repository.find_by_id.return_value = existing_sku
        mock_sku_repository.exists_by_code.return_value = False
        updated_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK-UPDATED",
            product_id=existing_sku.product_id,
            price=Decimal("949.99"),
        )
        mock_sku_repository.update.return_value = updated_sku
        
        # Execute
        result = await sku_service.update_sku(
            id=sku_id,
            sku_code="IPHONE15-128GB-BLACK-UPDATED",
            price=Decimal("949.99"),
            stock_quantity=45,
            reorder_level=15,
        )
        
        # Verify
        assert result == updated_sku
        mock_sku_repository.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_sku_not_found(self, sku_service, mock_sku_repository):
        """Test updating non-existent SKU raises exception."""
        # Setup
        sku_id = uuid4()
        mock_sku_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(SKUNotFoundException):
            await sku_service.update_sku(
                id=sku_id,
                sku_code="IPHONE15-128GB-BLACK",
                price=Decimal("999.99"),
                stock_quantity=50,
                reorder_level=10,
            )
    
    @pytest.mark.asyncio
    async def test_update_sku_duplicate_code(self, sku_service, mock_sku_repository):
        """Test updating SKU with duplicate code raises exception."""
        # Setup
        sku_id = uuid4()
        existing_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
        )
        mock_sku_repository.find_by_id.return_value = existing_sku
        mock_sku_repository.exists_by_code.return_value = True
        
        # Execute & Verify
        with pytest.raises(DuplicateSKUCodeException):
            await sku_service.update_sku(
                id=sku_id,
                sku_code="IPHONE15-256GB-BLACK",  # Different code
                price=Decimal("999.99"),
                stock_quantity=50,
                reorder_level=10,
            )


class TestSKUServiceUpdateStock:
    """Tests for SKUService.update_sku_stock()."""
    
    @pytest.mark.asyncio
    async def test_update_sku_stock_success(self, sku_service, mock_sku_repository):
        """Test successfully updating SKU stock."""
        # Setup
        sku_id = uuid4()
        existing_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
            stock_quantity=50,
        )
        mock_sku_repository.find_by_id.return_value = existing_sku
        updated_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=existing_sku.product_id,
            price=existing_sku.price,
            stock_quantity=75,
        )
        mock_sku_repository.update.return_value = updated_sku
        
        # Execute
        result = await sku_service.update_sku_stock(sku_id, stock_quantity=75)
        
        # Verify
        assert result == updated_sku
        mock_sku_repository.update.assert_called_once()
        updated_entity = mock_sku_repository.update.call_args[0][0]
        assert updated_entity.stock_quantity == 75
    
    @pytest.mark.asyncio
    async def test_update_sku_stock_not_found(self, sku_service, mock_sku_repository):
        """Test updating stock for non-existent SKU raises exception."""
        # Setup
        sku_id = uuid4()
        mock_sku_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(SKUNotFoundException):
            await sku_service.update_sku_stock(sku_id, stock_quantity=75)


class TestSKUServiceDelete:
    """Tests for SKUService.delete_sku()."""
    
    @pytest.mark.asyncio
    async def test_delete_sku_success(self, sku_service, mock_sku_repository):
        """Test successfully deleting SKU."""
        # Setup
        sku_id = uuid4()
        sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
        )
        mock_sku_repository.find_by_id.return_value = sku
        
        # Execute
        await sku_service.delete_sku(sku_id)
        
        # Verify
        mock_sku_repository.delete.assert_called_once()
        deleted_entity = mock_sku_repository.delete.call_args[0][0]
        assert deleted_entity.is_deleted() is True
    
    @pytest.mark.asyncio
    async def test_delete_sku_not_found(self, sku_service, mock_sku_repository):
        """Test deleting non-existent SKU raises exception."""
        # Setup
        sku_id = uuid4()
        mock_sku_repository.find_by_id.return_value = None
        
        # Execute & Verify
        with pytest.raises(SKUNotFoundException):
            await sku_service.delete_sku(sku_id)

