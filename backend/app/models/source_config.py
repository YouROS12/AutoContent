"""
Source Configuration Model
"""
from sqlalchemy import Column, Integer, String, JSON, DateTime, Enum as SQLEnum, Boolean
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class SourceType(str, enum.Enum):
    """Data source types"""
    WOOCOMMERCE = "woocommerce"
    SHOPIFY = "shopify"
    SCRAPER = "scraper"


class SourceConfig(Base):
    """Configuration for data sources"""

    __tablename__ = "source_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    source_type = Column(SQLEnum(SourceType), nullable=False, index=True)

    # Connection details (encrypted in production)
    config = Column(JSON, default=dict)
    # Example configs:
    # WooCommerce: {"url": "...", "consumer_key": "...", "consumer_secret": "..."}
    # Scraper: {"url": "...", "selectors": {...}}

    # Status
    is_active = Column(Boolean, default=True)
    last_sync = Column(DateTime(timezone=True), nullable=True)
    sync_status = Column(String, nullable=True)  # success, failed, in_progress

    # Stats
    total_products_synced = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<SourceConfig {self.name} ({self.source_type.value})>"
