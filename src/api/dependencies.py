"""
FastAPI dependencies.

Dependency injection setup for controllers and services.
"""

from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.v1.controllers.category_controller import CategoryController
from src.api.v1.controllers.product_controller import ProductController
from src.api.v1.controllers.sku_controller import SKUController
from src.application.services.category_service import CategoryService
from src.application.services.product_service import ProductService
from src.application.services.sku_service import SKUService
from src.infrastructure.database.session import get_db_session
from src.infrastructure.persistence.repositories.category_repository import (
    CategoryRepositoryImpl,
)
from src.infrastructure.persistence.repositories.product_repository import (
    ProductRepositoryImpl,
)
from src.infrastructure.persistence.repositories.sku_repository import (
    SKURepositoryImpl,
)


def get_category_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> CategoryRepositoryImpl:
    """
    Get category repository instance.
    
    Args:
        session: Database session (injected by FastAPI)
    
    Returns:
        Category repository instance
    """
    return CategoryRepositoryImpl(session)


def get_category_service(
    repository: Annotated[CategoryRepositoryImpl, Depends(get_category_repository)],
) -> CategoryService:
    """
    Get category service instance.
    
    Args:
        repository: Category repository (injected)
    
    Returns:
        Category service instance
    """
    return CategoryService(repository)


def get_category_controller(
    service: Annotated[CategoryService, Depends(get_category_service)],
) -> CategoryController:
    """
    Get category controller instance.
    
    Args:
        service: Category service (injected)
    
    Returns:
        Category controller instance
    """
    return CategoryController(service)


def get_product_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ProductRepositoryImpl:
    """
    Get product repository instance.
    
    Args:
        session: Database session (injected by FastAPI)
    
    Returns:
        Product repository instance
    """
    return ProductRepositoryImpl(session)


def get_product_service(
    product_repository: Annotated[ProductRepositoryImpl, Depends(get_product_repository)],
    category_repository: Annotated[CategoryRepositoryImpl, Depends(get_category_repository)],
) -> ProductService:
    """
    Get product service instance.
    
    Args:
        product_repository: Product repository (injected)
        category_repository: Category repository (injected, for validation)
    
    Returns:
        Product service instance
    """
    return ProductService(product_repository, category_repository)


def get_product_controller(
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ProductController:
    """
    Get product controller instance.
    
    Args:
        service: Product service (injected)
    
    Returns:
        Product controller instance
    """
    return ProductController(service)


def get_sku_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> SKURepositoryImpl:
    """
    Get SKU repository instance.
    
    Args:
        session: Database session (injected by FastAPI)
    
    Returns:
        SKU repository instance
    """
    return SKURepositoryImpl(session)


def get_sku_service(
    sku_repository: Annotated[SKURepositoryImpl, Depends(get_sku_repository)],
    product_repository: Annotated[ProductRepositoryImpl, Depends(get_product_repository)],
) -> SKUService:
    """
    Get SKU service instance.
    
    Args:
        sku_repository: SKU repository (injected)
        product_repository: Product repository (injected, for validation)
    
    Returns:
        SKU service instance
    """
    return SKUService(sku_repository, product_repository)


def get_sku_controller(
    service: Annotated[SKUService, Depends(get_sku_service)],
) -> SKUController:
    """
    Get SKU controller instance.
    
    Args:
        service: SKU service (injected)
    
    Returns:
        SKU controller instance
    """
    return SKUController(service)

