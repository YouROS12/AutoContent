"""
Product CRUD Operations
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from app.models.product import Product, SourceType
from app.schemas.product import ProductCreate, ProductUpdate


async def get_products(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    source_type: Optional[SourceType] = None
) -> tuple[List[Product], int]:
    """Get list of products with pagination"""
    query = select(Product)

    # Apply filters
    if category:
        query = query.where(Product.category == category)
    if source_type:
        query = query.where(Product.source_type == source_type)

    # Get total count
    count_query = select(func.count()).select_from(Product)
    if category:
        count_query = count_query.where(Product.category == category)
    if source_type:
        count_query = count_query.where(Product.source_type == source_type)

    result = await db.execute(count_query)
    total = result.scalar() or 0

    # Get products
    query = query.offset(skip).limit(limit).order_by(Product.created_at.desc())
    result = await db.execute(query)
    products = result.scalars().all()

    return products, total


async def get_product(db: AsyncSession, product_id: int) -> Optional[Product]:
    """Get a product by ID"""
    result = await db.execute(select(Product).where(Product.id == product_id))
    return result.scalar_one_or_none()


async def create_product(db: AsyncSession, product: ProductCreate) -> Product:
    """Create a new product"""
    db_product = Product(**product.model_dump())
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product


async def update_product(
    db: AsyncSession,
    product_id: int,
    product_update: ProductUpdate
) -> Optional[Product]:
    """Update a product"""
    result = await db.execute(select(Product).where(Product.id == product_id))
    db_product = result.scalar_one_or_none()

    if not db_product:
        return None

    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)

    await db.commit()
    await db.refresh(db_product)
    return db_product


async def delete_product(db: AsyncSession, product_id: int) -> bool:
    """Delete a product"""
    result = await db.execute(select(Product).where(Product.id == product_id))
    db_product = result.scalar_one_or_none()

    if not db_product:
        return False

    await db.delete(db_product)
    await db.commit()
    return True
