"""
Content Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.content import ContentType, ContentStatus


class ContentBase(BaseModel):
    """Base content schema"""
    product_id: int
    template_id: Optional[int] = None
    content_type: ContentType
    title: Optional[str] = None
    body: Optional[str] = None
    caption: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    featured_image: Optional[str] = None
    meta_description: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)


class ContentCreate(ContentBase):
    """Schema for creating content"""
    pass


class ContentUpdate(BaseModel):
    """Schema for updating content"""
    title: Optional[str] = None
    body: Optional[str] = None
    caption: Optional[str] = None
    hashtags: Optional[List[str]] = None
    images: Optional[List[str]] = None
    featured_image: Optional[str] = None
    meta_description: Optional[str] = None
    keywords: Optional[List[str]] = None
    status: Optional[ContentStatus] = None


class Content(ContentBase):
    """Schema for content response"""
    id: int
    status: ContentStatus
    ai_suggestions: Dict[str, Any] = Field(default_factory=dict)
    generation_params: Dict[str, Any] = Field(default_factory=dict)
    published_url: Optional[str] = None
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class GenerateContentRequest(BaseModel):
    """Schema for content generation request"""
    product_ids: List[int] = Field(..., min_length=1)
    content_type: ContentType
    template_id: Optional[int] = None
    generate_images: bool = True
    custom_prompt: Optional[str] = None
    tone: Optional[str] = Field(default="professional", description="Content tone: professional, casual, friendly, etc.")
    include_hashtags: bool = True
    max_hashtags: int = Field(default=10, ge=1, le=30)


class ContentList(BaseModel):
    """Schema for content list response"""
    total: int
    items: List[Content]
    page: int
    page_size: int
