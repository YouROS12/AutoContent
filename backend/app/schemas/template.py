"""
Template Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.template import TemplateType


class TemplateBase(BaseModel):
    """Base template schema"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    template_type: TemplateType
    config: Dict[str, Any] = Field(default_factory=dict)
    width: Optional[int] = Field(None, ge=1)
    height: Optional[int] = Field(None, ge=1)
    is_active: bool = True
    is_default: bool = False


class TemplateCreate(TemplateBase):
    """Schema for creating a template"""
    file_path: str


class TemplateUpdate(BaseModel):
    """Schema for updating a template"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class Template(TemplateBase):
    """Schema for template response"""
    id: int
    file_path: str
    preview_url: Optional[str] = None
    usage_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TemplateList(BaseModel):
    """Schema for template list response"""
    total: int
    items: List[Template]
