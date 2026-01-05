"""
Unit tests for SKUController.

Tests HTTP request/response handling in the controller layer.
Mocks service layer.
"""

import pytest
from unittest.mock import AsyncMock
from decimal import Decimal
from uuid import uuid4

from src.api.v1.controllers.sku_controller import SKUController
from src.api.v1.schemas.sku import (
    SKUCreateRequest,
    SKUUpdateRequest,
    SKUStockUpdateRequest,
)
from src.domain.entities.sku import SKU
from src.domain.exceptions import SKUNotFoundException


@pytest.fixture
def mock_sku_service():
    """Mock SKU service for testing."""
    return AsyncMock()


@pytest.fixture
def sku_controller(mock_sku_service):
    """SKU controller instance with mocked service."""
    return SKUController(mock_sku_service)


class TestSKUControllerCreate:
    """Tests for SKUController.create_sku()."""
    
    @pytest.mark.asyncio
    async def test_create_sku_success(self, sku_controller, mock_sku_service):
        """Test successful SKU creation."""
        # Setup
        product_id = uuid4()
        request = SKUCreateRequest(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=product_id,
            price=Decimal("999.99"),
            stock_quantity=50,
            reorder_level=10,
        )
        created_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=product_id,
            price=Decimal("999.99"),
            stock_quantity=50,
            reorder_level=10,
        )
        mock_sku_service.create_sku.return_value = created_sku
        
        # Execute
        result = await sku_controller.create_sku(product_id, request)
        
        # Verify
        assert result.sku_code == "IPHONE15-128GB-BLACK"
        assert result.price == "999.99"
        assert result.stock_quantity == 50
        mock_sku_service.create_sku.assert_called_once_with(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=product_id,
            price=Decimal("999.99"),
            stock_quantity=50,
            reorder_level=10,
            size=None,
            color=None,
        )


class TestSKUControllerList:
    """Tests for SKUController.list_skus_by_product()."""
    
    @pytest.mark.asyncio
    async def test_list_skus_by_product_success(self, sku_controller, mock_sku_service):
        """Test successfully listing SKUs for a product."""
        # Setup
        product_id = uuid4()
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
        mock_sku_service.list_skus_by_product.return_value = skus
        
        # Execute
        result = await sku_controller.list_skus_by_product(product_id)
        
        # Verify
        assert len(result) == 2
        assert result[0].sku_code == "IPHONE15-128GB-BLACK"
        assert result[1].sku_code == "IPHONE15-256GB-BLACK"
        mock_sku_service.list_skus_by_product.assert_called_once_with(
            product_id,
            include_deleted=False,
        )


class TestSKUControllerGet:
    """Tests for SKUController.get_sku()."""
    
    @pytest.mark.asyncio
    async def test_get_sku_success(self, sku_controller, mock_sku_service):
        """Test successfully retrieving SKU."""
        # Setup
        sku_id = uuid4()
        sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
        )
        mock_sku_service.get_sku_by_id.return_value = sku
        
        # Execute
        result = await sku_controller.get_sku(sku_id)
        
        # Verify
        assert result.sku_code == "IPHONE15-128GB-BLACK"
        assert result.price == "999.99"
        mock_sku_service.get_sku_by_id.assert_called_once_with(
            sku_id,
            include_deleted=False,
        )


class TestSKUControllerUpdate:
    """Tests for SKUController.update_sku()."""
    
    @pytest.mark.asyncio
    async def test_update_sku_success(self, sku_controller, mock_sku_service):
        """Test successfully updating SKU."""
        # Setup
        sku_id = uuid4()
        request = SKUUpdateRequest(
            sku_code="IPHONE15-128GB-BLACK-UPDATED",
            price=Decimal("949.99"),
            stock_quantity=45,
            reorder_level=15,
        )
        updated_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK-UPDATED",
            product_id=uuid4(),
            price=Decimal("949.99"),
            stock_quantity=45,
            reorder_level=15,
        )
        mock_sku_service.update_sku.return_value = updated_sku
        
        # Execute
        result = await sku_controller.update_sku(sku_id, request)
        
        # Verify
        assert result.sku_code == "IPHONE15-128GB-BLACK-UPDATED"
        assert result.price == "949.99"
        mock_sku_service.update_sku.assert_called_once_with(
            id=sku_id,
            sku_code="IPHONE15-128GB-BLACK-UPDATED",
            price=Decimal("949.99"),
            stock_quantity=45,
            reorder_level=15,
            size=None,
            color=None,
        )


class TestSKUControllerUpdateStock:
    """Tests for SKUController.update_sku_stock()."""
    
    @pytest.mark.asyncio
    async def test_update_sku_stock_success(self, sku_controller, mock_sku_service):
        """Test successfully updating SKU stock."""
        # Setup
        sku_id = uuid4()
        request = SKUStockUpdateRequest(stock_quantity=75)
        updated_sku = SKU.create(
            sku_code="IPHONE15-128GB-BLACK",
            product_id=uuid4(),
            price=Decimal("999.99"),
            stock_quantity=75,
        )
        mock_sku_service.update_sku_stock.return_value = updated_sku
        
        # Execute
        result = await sku_controller.update_sku_stock(sku_id, request)
        
        # Verify
        assert result.stock_quantity == 75
        mock_sku_service.update_sku_stock.assert_called_once_with(
            id=sku_id,
            stock_quantity=75,
        )


class TestSKUControllerDelete:
    """Tests for SKUController.delete_sku()."""
    
    @pytest.mark.asyncio
    async def test_delete_sku_success(self, sku_controller, mock_sku_service):
        """Test successfully deleting SKU."""
        # Setup
        sku_id = uuid4()
        
        # Execute
        result = await sku_controller.delete_sku(sku_id)
        
        # Verify
        assert result.status_code == 204
        mock_sku_service.delete_sku.assert_called_once_with(sku_id)
    
    @pytest.mark.asyncio
    async def test_delete_sku_not_found(self, sku_controller, mock_sku_service):
        """Test deleting non-existent SKU raises exception."""
        # Setup
        sku_id = uuid4()
        mock_sku_service.delete_sku.side_effect = SKUNotFoundException(sku_id)
        
        # Execute & Verify
        with pytest.raises(SKUNotFoundException):
            await sku_controller.delete_sku(sku_id)

