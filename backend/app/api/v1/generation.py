"""
Content Generation API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.content import GenerateContentRequest
from app.schemas.generation import GenerationJob, SuggestionResponse
from app.tasks.generation_tasks import generate_content_task
from app.services.analyzers.content_suggester import ContentSuggester

router = APIRouter()


@router.post("/suggestions", response_model=SuggestionResponse)
async def get_content_suggestions(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get AI-generated content suggestions for a product
    """
    from app.crud.product import get_product

    # Get product
    product = await get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Generate suggestions
    suggester = ContentSuggester()
    suggestions = await suggester.generate_suggestions(product)

    return suggestions


@router.post("/content", response_model=dict)
async def generate_content(
    request: GenerateContentRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Generate content for products
    This creates a background job and returns immediately
    """
    from app.crud.product import get_product

    # Validate products exist
    for product_id in request.product_ids:
        product = await get_product(db, product_id)
        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Product with ID {product_id} not found"
            )

    # Create Celery task
    task = generate_content_task.delay(request.model_dump())

    return {
        "success": True,
        "message": "Content generation started",
        "task_id": task.id,
        "status_url": f"/api/v1/generate/jobs/{task.id}"
    }


@router.get("/jobs/{task_id}", response_model=dict)
async def get_generation_job_status(task_id: str):
    """Get status of a generation job"""
    from app.core.celery_app import celery_app

    task = celery_app.AsyncResult(task_id)

    response = {
        "task_id": task_id,
        "status": task.state,
        "progress": 0
    }

    if task.state == "PENDING":
        response["message"] = "Task is waiting to be processed"
    elif task.state == "PROGRESS":
        response["progress"] = task.info.get("progress", 0)
        response["current_step"] = task.info.get("current_step", "")
    elif task.state == "SUCCESS":
        response["progress"] = 100
        response["result"] = task.result
    elif task.state == "FAILURE":
        response["error"] = str(task.info)

    return response
