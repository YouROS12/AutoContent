"""
Content Model
"""
from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class ContentType(str, enum.Enum):
    """Content types"""
    BLOG = "blog"
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TWITTER = "twitter"


class ContentStatus(str, enum.Enum):
    """Content status"""
    DRAFT = "draft"
    GENERATING = "generating"
    READY = "ready"
    PUBLISHED = "published"
    FAILED = "failed"


class Content(Base):
    """Content model for generated content"""

    __tablename__ = "contents"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    template_id = Column(Integer, ForeignKey("templates.id"), nullable=True)

    # Content details
    content_type = Column(SQLEnum(ContentType), nullable=False, index=True)
    status = Column(SQLEnum(ContentStatus), default=ContentStatus.DRAFT, index=True)

    # Text content
    title = Column(String, nullable=True)
    body = Column(Text, nullable=True)
    caption = Column(Text, nullable=True)
    hashtags = Column(JSON, default=list)

    # Media
    images = Column(JSON, default=list)  # Generated/composed images
    featured_image = Column(String, nullable=True)

    # AI metadata
    ai_suggestions = Column(JSON, default=dict)  # AI-generated suggestions
    generation_params = Column(JSON, default=dict)  # Parameters used for generation

    # SEO (for blogs)
    meta_description = Column(String, nullable=True)
    keywords = Column(JSON, default=list)

    # Publishing
    published_url = Column(String, nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Content {self.content_type.value} - {self.title or 'Untitled'}>"
