"""
Generation Job Model
"""
from sqlalchemy import Column, Integer, String, JSON, DateTime, Enum as SQLEnum, Float
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class JobStatus(str, enum.Enum):
    """Job status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobType(str, enum.Enum):
    """Job types"""
    CONTENT_GENERATION = "content_generation"
    IMAGE_GENERATION = "image_generation"
    PRODUCT_SYNC = "product_sync"
    BATCH_GENERATION = "batch_generation"


class GenerationJob(Base):
    """Background job tracking"""

    __tablename__ = "generation_jobs"

    id = Column(Integer, primary_key=True, index=True)
    celery_task_id = Column(String, unique=True, nullable=True, index=True)

    # Job details
    job_type = Column(SQLEnum(JobType), nullable=False, index=True)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING, index=True)

    # Input/Output
    input_data = Column(JSON, default=dict)  # Job input parameters
    result_data = Column(JSON, default=dict)  # Job results

    # Progress tracking
    progress = Column(Float, default=0.0)  # 0.0 to 100.0
    current_step = Column(String, nullable=True)
    total_steps = Column(Integer, nullable=True)

    # Error handling
    error_message = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)

    # Timing
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<GenerationJob {self.id} - {self.job_type.value} ({self.status.value})>"
