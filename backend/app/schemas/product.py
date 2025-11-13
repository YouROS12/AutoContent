"""
Product Schemas
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.product import SourceType


class ProductBase(BaseModel):
    """Base product schema"""
    name: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Optional[float] = Field(None, ge=0)
    sale_price: Optional[float] = Field(None, ge=0)
    currency: str = Field(default="USD", max_length=3)
    category: Optional[str] = None
    brand: Optional[str] = None
    sku: Optional[str] = None
    stock_status: Optional[str] = None
    images: List[str] = Field(default_factory=list)
    featured_image: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    product_url: Optional[str] = None


class ProductCreate(ProductBase):
    """Schema for creating a product"""
    source_type: SourceType = SourceType.MANUAL
    source_id: Optional[str] = None


class ProductUpdate(BaseModel):
    """Schema for updating a product"""
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Optional[float] = Field(None, ge=0)
    sale_price: Optional[float] = Field(None, ge=0)
    category: Optional[str] = None
    brand: Optional[str] = None
    sku: Optional[str] = None
    stock_status: Optional[str] = None
    images: Optional[List[str]] = None
    featured_image: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    product_url: Optional[str] = None


class Product(ProductBase):
    """Schema for product response"""
    id: int
    source_type: SourceType
    source_id: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProductImport(BaseModel):
    """Schema for bulk product import"""
    products: List[ProductCreate]


class ProductList(BaseModel):
    """Schema for product list response"""
    total: int
    items: List[Product]
    page: int
    page_size: int
