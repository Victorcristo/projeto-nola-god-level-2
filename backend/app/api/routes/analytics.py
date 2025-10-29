"""
Analytics API endpoints.

This module provides analytics endpoints for sales data including
top products, revenue analysis, and performance metrics.
"""

import logging
from datetime import datetime, date, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, and_, or_

from app.db.connection import get_db_read_only
from app.models import TopProductsRequest, TopProductsResponse, TopProduct

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/top-products",
            summary="Get top products analytics",
            response_model=TopProductsResponse,
            description="Returns top performing products by revenue with detailed analytics")
async def get_top_products(
    start_date: Optional[date] = Query(
        None, description="Start date for analysis (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(
        None, description="End date for analysis (YYYY-MM-DD)"),
    channel: Optional[str] = Query(
        None, description="Sales channel filter (e.g., 'ONLINE', 'RETAIL')"),
    store_id: Optional[int] = Query(None, description="Store ID filter"),
    limit: int = Query(
        10, ge=1, le=100, description="Number of top products to return"),
    db: AsyncSession = Depends(get_db_read_only)
) -> TopProductsResponse:
    """
    Get top products analytics with comprehensive metrics.

    This endpoint analyzes sales data to return the top performing products
    based on total revenue, with additional metrics like order count,
    quantity sold, and average prices.

    Args:
        start_date: Start date for analysis (defaults to 30 days ago)
        end_date: End date for analysis (defaults to today)
        channel: Filter by sales channel code
        store_id: Filter by specific store ID
        limit: Maximum number of products to return (1-100)
        db: Database session (injected)

    Returns:
        TopProductsResponse: Top products with detailed analytics
    """
    try:
        # Set default date range if not provided
        if not end_date:
            end_date = date.today()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Validate date range
        if start_date > end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="start_date must be before or equal to end_date"
            )

        # Build WHERE conditions
        where_conditions = [
            "s.sale_date >= :start_date",
            "s.sale_date <= :end_date",
            "s.payment_status = 'completed'"
        ]

        params = {
            "start_date": start_date,
            "end_date": end_date,
            "limit": limit
        }

        # Add optional filters
        if channel:
            where_conditions.append("sc.channel_code ILIKE :channel")
            params["channel"] = f"%{channel}%"

        if store_id:
            where_conditions.append("s.store_id = :store_id")
            params["store_id"] = store_id

        where_clause = " AND ".join(where_conditions)

        # Optimized SQL query for top products analytics
        query = text(f"""
            SELECT 
                p.id as product_id,
                p.product_code,
                p.name as product_name,
                p.category,
                p.brand,
                COUNT(DISTINCT s.id) as total_orders,
                SUM(si.quantity) as total_quantity,
                SUM(si.total_amount) as total_revenue,
                AVG(si.unit_price) as avg_price,
                AVG(si.quantity::decimal) as avg_order_quantity,
                -- Additional metrics for ranking
                SUM(si.total_amount) / COUNT(DISTINCT s.id) as avg_revenue_per_order
            FROM sale_items si
            INNER JOIN sales s ON si.sale_id = s.id
            INNER JOIN products p ON si.product_id = p.id
            INNER JOIN sales_channels sc ON s.channel_id = sc.id
            INNER JOIN stores st ON s.store_id = st.id
            WHERE {where_clause}
            GROUP BY 
                p.id, p.product_code, p.name, p.category, p.brand
            ORDER BY 
                total_revenue DESC,
                total_orders DESC,
                total_quantity DESC
            LIMIT :limit
        """)

        # Execute the query
        result = await db.execute(query, params)
        products_data = result.fetchall()

        # Convert to TopProduct models
        top_products = []
        for row in products_data:
            product = TopProduct(
                product_id=row.product_id,
                product_code=row.product_code,
                product_name=row.product_name,
                category=row.category,
                brand=row.brand,
                total_orders=row.total_orders,
                total_quantity=row.total_quantity,
                total_revenue=row.total_revenue,
                avg_price=row.avg_price,
                avg_order_quantity=row.avg_order_quantity
            )
            top_products.append(product)

        # Get total products count for the same filters (for metadata)
        count_query = text(f"""
            SELECT COUNT(DISTINCT p.id) as total_count
            FROM sale_items si
            INNER JOIN sales s ON si.sale_id = s.id
            INNER JOIN products p ON si.product_id = p.id
            INNER JOIN sales_channels sc ON s.channel_id = sc.id
            INNER JOIN stores st ON s.store_id = st.id
            WHERE {where_clause}
        """)

        count_result = await db.execute(count_query, {k: v for k, v in params.items() if k != 'limit'})
        total_products = count_result.scalar() or 0

        # Create request model for response
        request_filters = TopProductsRequest(
            start_date=start_date,
            end_date=end_date,
            channel=channel,
            store_id=store_id,
            limit=limit
        )

        # Format analysis period
        analysis_period = f"{start_date.isoformat()} to {end_date.isoformat()}"

        return TopProductsResponse(
            data=top_products,
            filters=request_filters,
            total_products_analyzed=total_products,
            analysis_period=analysis_period
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Failed to retrieve top products analytics: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve top products analytics: {str(e)}"
        )


@router.get("/top-products/by-category",
            summary="Get top products by category",
            description="Returns top performing products grouped by category")
async def get_top_products_by_category(
    start_date: Optional[date] = Query(
        None, description="Start date for analysis"),
    end_date: Optional[date] = Query(
        None, description="End date for analysis"),
    category: Optional[str] = Query(
        None, description="Filter by specific category"),
    limit_per_category: int = Query(
        5, ge=1, le=20, description="Products per category"),
    db: AsyncSession = Depends(get_db_read_only)
) -> dict:
    """
    Get top products analytics grouped by category.

    Returns the top performing products within each category,
    useful for category-specific analysis and recommendations.
    """
    try:
        # Set default date range
        if not end_date:
            end_date = date.today()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Build WHERE conditions
        where_conditions = [
            "s.sale_date >= :start_date",
            "s.sale_date <= :end_date",
            "s.payment_status = 'completed'",
            "p.category IS NOT NULL"
        ]

        params = {
            "start_date": start_date,
            "end_date": end_date,
            "limit_per_category": limit_per_category
        }

        if category:
            where_conditions.append("p.category ILIKE :category")
            params["category"] = f"%{category}%"

        where_clause = " AND ".join(where_conditions)

        # Query using window functions for top N per category
        query = text(f"""
            WITH ranked_products AS (
                SELECT 
                    p.id as product_id,
                    p.product_code,
                    p.name as product_name,
                    p.category,
                    p.brand,
                    COUNT(DISTINCT s.id) as total_orders,
                    SUM(si.quantity) as total_quantity,
                    SUM(si.total_amount) as total_revenue,
                    AVG(si.unit_price) as avg_price,
                    ROW_NUMBER() OVER (
                        PARTITION BY p.category 
                        ORDER BY SUM(si.total_amount) DESC, COUNT(DISTINCT s.id) DESC
                    ) as rank_in_category
                FROM sale_items si
                INNER JOIN sales s ON si.sale_id = s.id
                INNER JOIN products p ON si.product_id = p.id
                WHERE {where_clause}
                GROUP BY p.id, p.product_code, p.name, p.category, p.brand
            )
            SELECT *
            FROM ranked_products
            WHERE rank_in_category <= :limit_per_category
            ORDER BY category, rank_in_category
        """)

        result = await db.execute(query, params)
        products_data = result.fetchall()

        # Group by category
        categories = {}
        for row in products_data:
            category_name = row.category
            if category_name not in categories:
                categories[category_name] = []

            product = {
                "product_id": row.product_id,
                "product_code": row.product_code,
                "product_name": row.product_name,
                "brand": row.brand,
                "total_orders": row.total_orders,
                "total_quantity": row.total_quantity,
                "total_revenue": float(row.total_revenue),
                "avg_price": float(row.avg_price),
                "rank_in_category": row.rank_in_category
            }
            categories[category_name].append(product)

        return {
            "data": categories,
            "analysis_period": f"{start_date.isoformat()} to {end_date.isoformat()}",
            "filters": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "category": category,
                "limit_per_category": limit_per_category
            },
            "total_categories": len(categories)
        }

    except Exception as e:
        logger.error(
            f"Failed to retrieve top products by category: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve top products by category: {str(e)}"
        )


@router.get("/products/performance-trends",
            summary="Get product performance trends",
            description="Returns performance trends for specific products over time")
async def get_product_performance_trends(
    product_ids: str = Query(...,
                             description="Comma-separated product IDs (e.g., '1,2,3')"),
    start_date: Optional[date] = Query(
        None, description="Start date for analysis"),
    end_date: Optional[date] = Query(
        None, description="End date for analysis"),
    group_by: str = Query("week", regex="^(day|week|month)$",
                          description="Grouping period"),
    db: AsyncSession = Depends(get_db_read_only)
) -> dict:
    """
    Get performance trends for specific products over time.

    Useful for analyzing how product performance changes over time,
    identifying seasonal patterns, and tracking the impact of promotions.
    """
    try:
        # Parse product IDs
        try:
            product_id_list = [int(pid.strip())
                               for pid in product_ids.split(',') if pid.strip()]
            if not product_id_list:
                raise ValueError("No valid product IDs provided")
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid product IDs format: {str(e)}"
            )

        # Set default date range
        if not end_date:
            end_date = date.today()
        if not start_date:
            start_date = end_date - timedelta(days=90)  # 3 months default

        # Determine date grouping format
        date_formats = {
            "day": "YYYY-MM-DD",
            "week": "YYYY-\"W\"IW",  # ISO week
            "month": "YYYY-MM"
        }

        date_trunc = {
            "day": "day",
            "week": "week",
            "month": "month"
        }

        # Build parameterized query
        query = text(f"""
            SELECT 
                p.id as product_id,
                p.product_code,
                p.name as product_name,
                TO_CHAR(DATE_TRUNC(:group_by, s.sale_date), :date_format) as period,
                DATE_TRUNC(:group_by, s.sale_date) as period_date,
                COUNT(DISTINCT s.id) as total_orders,
                SUM(si.quantity) as total_quantity,
                SUM(si.total_amount) as total_revenue,
                AVG(si.unit_price) as avg_price
            FROM sale_items si
            INNER JOIN sales s ON si.sale_id = s.id
            INNER JOIN products p ON si.product_id = p.id
            WHERE s.sale_date >= :start_date
              AND s.sale_date <= :end_date
              AND s.payment_status = 'completed'
              AND p.id = ANY(:product_ids)
            GROUP BY 
                p.id, p.product_code, p.name, 
                DATE_TRUNC(:group_by, s.sale_date),
                TO_CHAR(DATE_TRUNC(:group_by, s.sale_date), :date_format)
            ORDER BY 
                p.id, period_date
        """)

        params = {
            "start_date": start_date,
            "end_date": end_date,
            "product_ids": product_id_list,
            "group_by": date_trunc[group_by],
            "date_format": date_formats[group_by]
        }

        result = await db.execute(query, params)
        trends_data = result.fetchall()

        # Group by product
        products_trends = {}
        for row in trends_data:
            product_id = row.product_id
            if product_id not in products_trends:
                products_trends[product_id] = {
                    "product_id": product_id,
                    "product_code": row.product_code,
                    "product_name": row.product_name,
                    "trends": []
                }

            trend_point = {
                "period": row.period,
                "period_date": row.period_date.isoformat(),
                "total_orders": row.total_orders,
                "total_quantity": row.total_quantity,
                "total_revenue": float(row.total_revenue),
                "avg_price": float(row.avg_price)
            }
            products_trends[product_id]["trends"].append(trend_point)

        return {
            "data": list(products_trends.values()),
            "analysis_period": f"{start_date.isoformat()} to {end_date.isoformat()}",
            "group_by": group_by,
            "total_products": len(products_trends)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Failed to retrieve product performance trends: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve product performance trends: {str(e)}"
        )
