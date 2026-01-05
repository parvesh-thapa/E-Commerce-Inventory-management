"""
FastAPI application entry point.

Creates and configures the FastAPI application.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware.error_handler import (
    domain_exception_handler,
    validation_exception_handler,
    value_error_handler,
    generic_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from src.domain.exceptions import DomainException
from src.api.v1.routes import categories, products, skus

# Create FastAPI app
app = FastAPI(
    title="Inventory Management Service",
    description="E-commerce Inventory Management Service API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware (allow all origins for now - adjust for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register exception handlers
# Order matters: more specific handlers first
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(DomainException, domain_exception_handler)
app.add_exception_handler(ValueError, value_error_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Include routers
app.include_router(
    categories.router,
    prefix="/api/v1",
)
app.include_router(
    products.router,
    prefix="/api/v1",
)
app.include_router(
    skus.router,
    prefix="/api/v1",
)

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Inventory Management Service API",
        "version": "1.0.0",
        "docs": "/docs",
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

