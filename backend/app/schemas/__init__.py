"""
Pydantic Schemas for API validation
"""
from app.schemas.user import User, UserCreate, UserLogin, Token
from app.schemas.product import Product, ProductCreate, ProductUpdate, ProductImport
from app.schemas.content import Content, ContentCreate, ContentUpdate, GenerateContentRequest
from app.schemas.template import Template, TemplateCreate, TemplateUpdate
from app.schemas.generation import GenerationJob, SuggestionResponse

__all__ = [
    "User", "UserCreate", "UserLogin", "Token",
    "Product", "ProductCreate", "ProductUpdate", "ProductImport",
    "Content", "ContentCreate", "ContentUpdate", "GenerateContentRequest",
    "Template", "TemplateCreate", "TemplateUpdate",
    "GenerationJob", "SuggestionResponse"
]
