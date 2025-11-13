"""
Content API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.core.database import get_db
from app.schemas.content import Content, ContentCreate, ContentUpdate, ContentList
from app.models.content import Content as ContentModel, ContentType, ContentStatus

router = APIRouter()


@router.get("/", response_model=ContentList)
async def get_content_list(
    skip: int = 0,
    limit: int = 100,
    content_type: Optional[ContentType] = None,
    status_filter: Optional[ContentStatus] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get list of content"""
    query = select(ContentModel)

    # Apply filters
    if content_type:
        query = query.where(ContentModel.content_type == content_type)
    if status_filter:
        query = query.where(ContentModel.status == status_filter)

    # Get total count
    count_query = select(func.count()).select_from(ContentModel)
    if content_type:
        count_query = count_query.where(ContentModel.content_type == content_type)
    if status_filter:
        count_query = count_query.where(ContentModel.status == status_filter)

    result = await db.execute(count_query)
    total = result.scalar() or 0

    # Get content
    query = query.offset(skip).limit(limit).order_by(ContentModel.created_at.desc())
    result = await db.execute(query)
    content_items = result.scalars().all()

    return {
        "total": total,
        "items": content_items,
        "page": skip // limit + 1,
        "page_size": limit
    }


@router.get("/{content_id}", response_model=Content)
async def get_content(
    content_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get content by ID"""
    result = await db.execute(
        select(ContentModel).where(ContentModel.id == content_id)
    )
    content = result.scalar_one_or_none()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    return content


@router.post("/", response_model=Content, status_code=status.HTTP_201_CREATED)
async def create_content(
    content: ContentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create new content"""
    db_content = ContentModel(**content.model_dump())
    db.add(db_content)
    await db.commit()
    await db.refresh(db_content)
    return db_content


@router.put("/{content_id}", response_model=Content)
async def update_content(
    content_id: int,
    content_update: ContentUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update content"""
    result = await db.execute(
        select(ContentModel).where(ContentModel.id == content_id)
    )
    db_content = result.scalar_one_or_none()

    if not db_content:
        raise HTTPException(status_code=404, detail="Content not found")

    update_data = content_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_content, field, value)

    await db.commit()
    await db.refresh(db_content)
    return db_content


@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_content(
    content_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete content"""
    result = await db.execute(
        select(ContentModel).where(ContentModel.id == content_id)
    )
    db_content = result.scalar_one_or_none()

    if not db_content:
        raise HTTPException(status_code=404, detail="Content not found")

    await db.delete(db_content)
    await db.commit()
    return None
