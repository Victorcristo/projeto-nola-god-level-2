"""
Sales-related API endpoints.

This module provides CRUD operations for sales including
listing, creating, updating, and analytics endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Query
from app.db.connection import database

router = APIRouter()


@router.get("/", summary="List all sales")
async def get_sales(
    skip: int = Query(0, ge=0, description="Number of sales to skip"),
    limit: int = Query(100, ge=1, le=1000,
                       description="Number of sales to return"),
    store_id: Optional[int] = Query(None, description="Filter by store ID"),
    channel_id: Optional[int] = Query(None, description="Filter by channel ID")
) -> dict:
    """Get a list of all sales with pagination and filters."""
    try:
        # Build WHERE clause based on filters
        where_conditions = ["1=1"]
        params = []

        if store_id:
            where_conditions.append(f"store_id = ${len(params) + 1}")
            params.append(store_id)

        if channel_id:
            where_conditions.append(f"channel_id = ${len(params) + 1}")
            params.append(channel_id)

        where_clause = " AND ".join(where_conditions)

        # Get total count
        count_query = f"SELECT COUNT(*) FROM sales WHERE {where_clause}"
        total = await database.execute_one(count_query, *params)
        total_count = total['count'] if total else 0

        # Get sales with pagination
        params.extend([limit, skip])
        query = f"""
            SELECT s.id, s.sale_code, s.store_id, s.channel_id, s.customer_id,
                   s.sale_date, s.sale_time, s.total_amount, s.discount_amount,
                   s.tax_amount, s.net_amount, s.payment_method, s.payment_status,
                   st.name as store_name, sc.name as channel_name,
                   c.first_name || ' ' || c.last_name as customer_name
            FROM sales s
            LEFT JOIN stores st ON s.store_id = st.id
            LEFT JOIN sales_channels sc ON s.channel_id = sc.id
            LEFT JOIN customers c ON s.customer_id = c.id
            WHERE {where_clause}
            ORDER BY s.sale_date DESC, s.created_at DESC
            LIMIT ${len(params) - 1} OFFSET ${len(params)}
        """

        sales = await database.execute_query(query, *params)

        return {
            "data": [dict(sale) for sale in sales],
            "total": total_count,
            "skip": skip,
            "limit": limit,
            "filters": {
                "store_id": store_id,
                "channel_id": channel_id
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve sales: {str(e)}"
        )


@router.get("/analytics/summary", summary="Sales analytics summary")
async def get_sales_summary(
    days: int = Query(30, ge=1, le=365,
                      description="Number of days to analyze")
) -> dict:
    """Get sales analytics summary for the specified period."""
    try:
        query = """
            SELECT 
                COUNT(*) as total_sales,
                SUM(net_amount) as total_revenue,
                AVG(net_amount) as avg_ticket_size,
                COUNT(DISTINCT customer_id) as unique_customers,
                COUNT(DISTINCT store_id) as active_stores
            FROM sales
            WHERE sale_date >= CURRENT_DATE - INTERVAL '%s days'
              AND payment_status = 'completed'
        """

        summary = await database.execute_one(query, days)

        # Get top performing stores
        top_stores_query = """
            SELECT s.store_id, st.name, SUM(s.net_amount) as revenue,
                   COUNT(*) as transactions
            FROM sales s
            JOIN stores st ON s.store_id = st.id
            WHERE s.sale_date >= CURRENT_DATE - INTERVAL '%s days'
              AND s.payment_status = 'completed'
            GROUP BY s.store_id, st.name
            ORDER BY revenue DESC
            LIMIT 5
        """

        top_stores = await database.execute_query(top_stores_query, days)

        return {
            "period_days": days,
            "summary": dict(summary) if summary else {},
            "top_stores": [dict(store) for store in top_stores]
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve sales analytics: {str(e)}"
        )
