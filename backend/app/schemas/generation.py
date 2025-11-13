"""
Generation Job Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.models.generation_job import JobStatus, JobType


class GenerationJobBase(BaseModel):
    """Base generation job schema"""
    job_type: JobType
    input_data: Dict[str, Any] = Field(default_factory=dict)


class GenerationJobCreate(GenerationJobBase):
    """Schema for creating a generation job"""
    pass


class GenerationJob(GenerationJobBase):
    """Schema for generation job response"""
    id: int
    celery_task_id: Optional[str] = None
    status: JobStatus
    result_data: Dict[str, Any] = Field(default_factory=dict)
    progress: float
    current_step: Optional[str] = None
    total_steps: Optional[int] = None
    error_message: Optional[str] = None
    retry_count: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SuggestionItem(BaseModel):
    """Schema for a single content suggestion"""
    title: str
    description: str
    content_type: str
    relevance_score: float = Field(..., ge=0, le=1)
    key_points: List[str] = Field(default_factory=list)
    suggested_tone: str
    estimated_engagement: str


class SuggestionResponse(BaseModel):
    """Schema for AI content suggestions response"""
    product_id: int
    product_name: str
    suggestions: List[SuggestionItem]
    generated_at: datetime
