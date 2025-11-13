"""
Template API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
import os
import shutil
from datetime import datetime

from app.core.database import get_db
from app.core.config import settings
from app.schemas.template import Template, TemplateCreate, TemplateUpdate, TemplateList
from app.models.template import Template as TemplateModel, TemplateType

router = APIRouter()


@router.get("/", response_model=TemplateList)
async def get_templates(
    template_type: Optional[TemplateType] = None,
    is_active: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """Get list of templates"""
    query = select(TemplateModel)

    # Apply filters
    if template_type:
        query = query.where(TemplateModel.template_type == template_type)
    if is_active is not None:
        query = query.where(TemplateModel.is_active == is_active)

    # Get total count
    count_query = select(func.count()).select_from(TemplateModel)
    if template_type:
        count_query = count_query.where(TemplateModel.template_type == template_type)
    if is_active is not None:
        count_query = count_query.where(TemplateModel.is_active == is_active)

    result = await db.execute(count_query)
    total = result.scalar() or 0

    # Get templates
    query = query.order_by(TemplateModel.usage_count.desc())
    result = await db.execute(query)
    templates = result.scalars().all()

    return {
        "total": total,
        "items": templates
    }


@router.get("/{template_id}", response_model=Template)
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get template by ID"""
    result = await db.execute(
        select(TemplateModel).where(TemplateModel.id == template_id)
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    return template


@router.post("/upload", response_model=Template, status_code=status.HTTP_201_CREATED)
async def upload_template(
    name: str,
    template_type: TemplateType,
    file: UploadFile = File(...),
    description: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Upload a new template"""
    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Create filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{template_type.value}_{timestamp}_{file.filename}"
    file_path = os.path.join(settings.TEMPLATE_DIR, filename)

    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Create template record
    template_data = {
        "name": name,
        "description": description,
        "template_type": template_type,
        "file_path": file_path,
        "preview_url": f"/templates/{filename}"
    }

    db_template = TemplateModel(**template_data)
    db.add(db_template)
    await db.commit()
    await db.refresh(db_template)

    return db_template


@router.put("/{template_id}", response_model=Template)
async def update_template(
    template_id: int,
    template_update: TemplateUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update template"""
    result = await db.execute(
        select(TemplateModel).where(TemplateModel.id == template_id)
    )
    db_template = result.scalar_one_or_none()

    if not db_template:
        raise HTTPException(status_code=404, detail="Template not found")

    update_data = template_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_template, field, value)

    await db.commit()
    await db.refresh(db_template)
    return db_template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete template"""
    result = await db.execute(
        select(TemplateModel).where(TemplateModel.id == template_id)
    )
    db_template = result.scalar_one_or_none()

    if not db_template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Delete file
    if os.path.exists(db_template.file_path):
        os.remove(db_template.file_path)

    await db.delete(db_template)
    await db.commit()
    return None
