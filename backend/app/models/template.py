"""
Template Model
"""
from sqlalchemy import Column, Integer, String, Text, JSON, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class TemplateType(str, enum.Enum):
    """Template types"""
    INSTAGRAM = "instagram"
    BLOG_HEADER = "blog_header"
    FACEBOOK = "facebook"
    TWITTER = "twitter"


class Template(Base):
    """Template model for content templates"""

    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    template_type = Column(SQLEnum(TemplateType), nullable=False, index=True)

    # File information
    file_path = Column(String, nullable=False)  # Path to template image
    preview_url = Column(String, nullable=True)  # Preview image URL

    # Configuration
    config = Column(JSON, default=dict)  # Template-specific configuration
    # Example config: {
    #   "text_positions": {"title": {"x": 100, "y": 50}},
    #   "image_position": {"x": 0, "y": 200, "width": 1080, "height": 800},
    #   "colors": {"primary": "#000000", "secondary": "#FFFFFF"}
    # }

    # Dimensions
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)

    # Status
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)

    # Usage stats
    usage_count = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Template {self.name}>"
