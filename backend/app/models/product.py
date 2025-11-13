"""
Product Model
"""
from sqlalchemy import Column, Integer, String, Float, Text, JSON, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class SourceType(str, enum.Enum):
    """Product source types"""
    EXCEL = "excel"
    WOOCOMMERCE = "woocommerce"
    SCRAPER = "scraper"
    MANUAL = "manual"


class Product(Base):
    """Product model"""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    source_type = Column(SQLEnum(SourceType), default=SourceType.MANUAL, nullable=False)
    source_id = Column(String, nullable=True)  # External ID from source
    name = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    short_description = Column(Text, nullable=True)
    price = Column(Float, nullable=True)
    sale_price = Column(Float, nullable=True)
    currency = Column(String(3), default="USD")
    category = Column(String, nullable=True, index=True)
    brand = Column(String, nullable=True)
    sku = Column(String, nullable=True, unique=True)
    stock_status = Column(String, nullable=True)

    # Images
    images = Column(JSON, default=list)  # List of image URLs
    featured_image = Column(String, nullable=True)

    # Metadata
    metadata = Column(JSON, default=dict)  # Additional product data
    tags = Column(JSON, default=list)  # Product tags

    # URLs
    product_url = Column(String, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Product {self.name}>"
