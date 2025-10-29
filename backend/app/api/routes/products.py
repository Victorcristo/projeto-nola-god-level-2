"""
Product-related API endpoints.

This module provides CRUD operations for products including
listing, searching, and product analytics.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Query
from app.db.connection import database

router = APIRouter()


@router.get("/", summary="List all products")
async def get_products(
    skip: int = Query(0, ge=0, description="Number of products to skip"),
    limit: int = Query(100, ge=1, le=1000,
                       description="Number of products to return"),
    category: Optional[str] = Query(None, description="Filter by category"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    search: Optional[str] = Query(None, description="Search in product name")
) -> dict:
    """Get a list of all products with pagination and filters."""
    try:
        # Build WHERE clause based on filters
        where_conditions = ["is_active = true"]
        params = []

        if category:
            where_conditions.append(f"category ILIKE ${len(params) + 1}")
            params.append(f"%{category}%")

        if brand:
            where_conditions.append(f"brand ILIKE ${len(params) + 1}")
            params.append(f"%{brand}%")

        if search:
            where_conditions.append(f"name ILIKE ${len(params) + 1}")
            params.append(f"%{search}%")

        where_clause = " AND ".join(where_conditions)

        # Get total count
        count_query = f"SELECT COUNT(*) FROM products WHERE {where_clause}"
        total = await database.execute_one(count_query, *params)
        total_count = total['count'] if total else 0

        # Get products with pagination
        params.extend([limit, skip])
        query = f"""
            SELECT id, product_code, name, description, category, brand,
                   unit_price, cost_price, barcode, weight, dimensions,
                   is_active, created_at, updated_at
            FROM products
            WHERE {where_clause}
            ORDER BY name ASC
            LIMIT ${len(params) - 1} OFFSET ${len(params)}
        """

        products = await database.execute_query(query, *params)

        return {
            "data": [dict(product) for product in products],
            "total": total_count,
            "skip": skip,
            "limit": limit,
            "filters": {
                "category": category,
                "brand": brand,
                "search": search
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve products: {str(e)}"
        )


@router.get("/categories", summary="Get product categories")
async def get_categories() -> dict:
    """Get list of all product categories."""
    try:
        query = """
            SELECT category, COUNT(*) as product_count
            FROM products
            WHERE is_active = true
            GROUP BY category
            ORDER BY category ASC
        """

        categories = await database.execute_query(query)

        return {
            "data": [dict(cat) for cat in categories]
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve categories: {str(e)}"
        )


@router.get("/brands", summary="Get product brands")
async def get_brands() -> dict:
    """Get list of all product brands."""
    try:
        query = """
            SELECT brand, COUNT(*) as product_count
            FROM products
            WHERE is_active = true
            GROUP BY brand
            ORDER BY brand ASC
        """

        brands = await database.execute_query(query)

        return {
            "data": [dict(brand) for brand in brands]
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve brands: {str(e)}"
        )
