"""
Product API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import pandas as pd
import io

from app.core.database import get_db
from app.schemas.product import Product, ProductCreate, ProductUpdate, ProductList
from app.crud import product as crud_product
from app.models.product import SourceType

router = APIRouter()


@router.get("/", response_model=ProductList)
async def get_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    source_type: Optional[SourceType] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get list of products"""
    products, total = await crud_product.get_products(
        db=db,
        skip=skip,
        limit=limit,
        category=category,
        source_type=source_type
    )
    return {
        "total": total,
        "items": products,
        "page": skip // limit + 1,
        "page_size": limit
    }


@router.get("/{product_id}", response_model=Product)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a product by ID"""
    product = await crud_product.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new product"""
    return await crud_product.create_product(db, product)


@router.put("/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product: ProductUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a product"""
    updated_product = await crud_product.update_product(db, product_id, product)
    if not updated_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated_product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a product"""
    success = await crud_product.delete_product(db, product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return None


@router.post("/import/excel", response_model=dict)
async def import_products_from_excel(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Import products from Excel file
    Expected columns: name, description, price, category, image_url
    """
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail="File must be an Excel file (.xlsx or .xls)"
        )

    try:
        # Read Excel file
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))

        # Validate required columns
        required_columns = ['name']
        if not all(col in df.columns for col in required_columns):
            raise HTTPException(
                status_code=400,
                detail=f"Excel file must contain columns: {', '.join(required_columns)}"
            )

        # Import products
        imported_count = 0
        errors = []

        for index, row in df.iterrows():
            try:
                product_data = {
                    "name": row['name'],
                    "description": row.get('description', ''),
                    "price": float(row['price']) if 'price' in row and pd.notna(row['price']) else None,
                    "category": row.get('category', ''),
                    "brand": row.get('brand', ''),
                    "sku": row.get('sku', ''),
                    "source_type": SourceType.EXCEL,
                    "images": [row['image_url']] if 'image_url' in row and pd.notna(row['image_url']) else [],
                    "featured_image": row.get('image_url', '') if 'image_url' in row and pd.notna(row['image_url']) else None
                }

                product = ProductCreate(**product_data)
                await crud_product.create_product(db, product)
                imported_count += 1

            except Exception as e:
                errors.append(f"Row {index + 1}: {str(e)}")

        return {
            "success": True,
            "imported_count": imported_count,
            "total_rows": len(df),
            "errors": errors
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to import products: {str(e)}")
