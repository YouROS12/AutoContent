"""
Main API Router
"""
from fastapi import APIRouter
from app.api.v1 import products, content, generation, templates

api_router = APIRouter()

# Include routers
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
api_router.include_router(generation.router, prefix="/generate", tags=["generation"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
