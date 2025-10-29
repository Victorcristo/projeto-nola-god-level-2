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
from app.models import (
    TopProductsRequest, TopProductsResponse, TopProduct,
    DeliveryTimeByRegion, DeliveryTimeResponse,
    InactiveCustomer, InactiveCustomersResponse,
    DailySalesTrend, SalesTrendsResponse, PeriodComparison
)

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


@router.get("/delivery-time",
            summary="Get delivery time analytics by region",
            response_model=DeliveryTimeResponse,
            description="Returns average delivery time analytics grouped by region")
async def get_delivery_time_analytics(
    start_date: Optional[date] = Query(
        None, description="Start date for analysis"),
    end_date: Optional[date] = Query(
        None, description="End date for analysis"),
    region_type: str = Query(
        "city", regex="^(city|state)$", description="Group by city or state"),
    min_deliveries: int = Query(
        5, ge=1, description="Minimum deliveries required for region"),
    db: AsyncSession = Depends(get_db_read_only)
) -> DeliveryTimeResponse:
    """
    Get delivery time analytics grouped by region.

    Analyzes delivery performance by calculating average, min, max, and median
    delivery times for each region. Requires delivery data to be available.

    Note: This assumes delivery dates are stored in a separate deliveries table
    or as additional fields in the sales table. For demo purposes, we'll simulate
    delivery times based on sale date + random delivery period.
    """
    try:
        # Set default date range
        if not end_date:
            end_date = date.today()
        if not start_date:
            start_date = end_date - timedelta(days=90)  # 3 months default

        # Select region field based on region_type
        region_field = "c.city" if region_type == "city" else "c.state"
        region_label = "city" if region_type == "city" else "state"

        # Query for delivery time analytics
        # Note: This simulates delivery times by adding 1-7 days to sale date
        # In a real system, you would have actual delivery dates
        query = text(f"""
            WITH delivery_data AS (
                SELECT 
                    {region_field} as region,
                    s.sale_date,
                    -- Simulate delivery date (1-7 days after sale)
                    s.sale_date + INTERVAL '1 day' * (
                        1 + (EXTRACT(DOY FROM s.sale_date)::int + s.id) % 7
                    ) as estimated_delivery_date,
                    s.id as sale_id
                FROM sales s
                INNER JOIN customers c ON s.customer_id = c.id
                WHERE s.sale_date >= :start_date
                  AND s.sale_date <= :end_date
                  AND s.payment_status = 'completed'
                  AND {region_field} IS NOT NULL
                  AND {region_field} != ''
            ),
            delivery_times AS (
                SELECT 
                    region,
                    sale_id,
                    (estimated_delivery_date - sale_date) as delivery_days
                FROM delivery_data
            ),
            regional_stats AS (
                SELECT 
                    region,
                    COUNT(*) as total_deliveries,
                    AVG(delivery_days) as avg_delivery_days,
                    MIN(delivery_days) as min_delivery_days,
                    MAX(delivery_days) as max_delivery_days,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY delivery_days) as median_delivery_days
                FROM delivery_times
                GROUP BY region
                HAVING COUNT(*) >= :min_deliveries
            )
            SELECT * FROM regional_stats
            ORDER BY avg_delivery_days ASC, total_deliveries DESC
        """)

        params = {
            "start_date": start_date,
            "end_date": end_date,
            "min_deliveries": min_deliveries
        }

        result = await db.execute(query, params)
        delivery_data = result.fetchall()

        # Convert to response models
        delivery_analytics = []
        total_deliveries = 0

        for row in delivery_data:
            delivery_region = DeliveryTimeByRegion(
                region=row.region,
                total_deliveries=row.total_deliveries,
                avg_delivery_days=row.avg_delivery_days,
                min_delivery_days=row.min_delivery_days,
                max_delivery_days=row.max_delivery_days,
                median_delivery_days=row.median_delivery_days
            )
            delivery_analytics.append(delivery_region)
            total_deliveries += row.total_deliveries

        # Calculate overall average
        overall_avg = sum(r.avg_delivery_days * r.total_deliveries for r in delivery_analytics) / \
            total_deliveries if total_deliveries > 0 else 0

        return DeliveryTimeResponse(
            data=delivery_analytics,
            analysis_period=f"{start_date.isoformat()} to {end_date.isoformat()}",
            total_deliveries_analyzed=total_deliveries,
            overall_avg_delivery_days=overall_avg
        )

    except Exception as e:
        logger.error(
            f"Failed to retrieve delivery time analytics: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve delivery time analytics: {str(e)}"
        )


@router.get("/inactive-customers",
            summary="Get inactive customers analytics",
            response_model=InactiveCustomersResponse,
            description="Returns customers with 3+ orders but no purchases in last 30+ days")
async def get_inactive_customers(
    min_orders: int = Query(
        3, ge=1, description="Minimum historical orders required"),
    days_inactive: int = Query(
        30, ge=1, description="Days since last purchase"),
    min_total_spent: Optional[float] = Query(
        None, description="Minimum total spent filter"),
    limit: int = Query(
        50, ge=1, le=500, description="Maximum customers to return"),
    db: AsyncSession = Depends(get_db_read_only)
) -> InactiveCustomersResponse:
    """
    Get analytics for inactive customers.

    Identifies valuable customers who have made multiple purchases
    but haven't bought anything recently, making them candidates
    for re-engagement campaigns.
    """
    try:
        # Build WHERE clause for minimum spent filter
        min_spent_condition = ""
        params = {
            "min_orders": min_orders,
            "days_inactive": days_inactive,
            "limit": limit
        }

        if min_total_spent:
            min_spent_condition = "AND customer_totals.total_spent >= :min_total_spent"
            params["min_total_spent"] = min_total_spent

        # Complex query to find inactive customers
        query = text(f"""
            WITH customer_totals AS (
                SELECT 
                    c.id as customer_id,
                    c.customer_code,
                    c.first_name || ' ' || c.last_name as customer_name,
                    c.email,
                    c.phone,
                    c.city,
                    c.state,
                    COUNT(s.id) as total_orders,
                    SUM(s.net_amount) as total_spent,
                    AVG(s.net_amount) as avg_order_value,
                    MAX(s.sale_date) as last_purchase_date,
                    CURRENT_DATE - MAX(s.sale_date) as days_since_last_purchase
                FROM customers c
                INNER JOIN sales s ON c.id = s.customer_id
                WHERE s.payment_status = 'completed'
                  AND c.is_active = true
                GROUP BY c.id, c.customer_code, c.first_name, c.last_name, 
                         c.email, c.phone, c.city, c.state
                HAVING COUNT(s.id) >= :min_orders
                   AND CURRENT_DATE - MAX(s.sale_date) >= :days_inactive
                   {min_spent_condition}
            ),
            customer_segments AS (
                SELECT *,
                    CASE 
                        WHEN total_spent >= 5000 THEN 'VIP'
                        WHEN total_spent >= 2000 THEN 'Premium'
                        WHEN total_spent >= 500 THEN 'Regular'
                        ELSE 'Basic'
                    END as customer_segment
                FROM customer_totals
            )
            SELECT * FROM customer_segments
            ORDER BY total_spent DESC, last_purchase_date DESC
            LIMIT :limit
        """)

        result = await db.execute(query, params)
        inactive_data = result.fetchall()

        # Convert to response models
        inactive_customers = []
        segments_count = {"VIP": 0, "Premium": 0, "Regular": 0, "Basic": 0}
        total_revenue_at_risk = 0

        for row in inactive_data:
            customer = InactiveCustomer(
                customer_id=row.customer_id,
                customer_code=row.customer_code,
                customer_name=row.customer_name,
                email=row.email,
                phone=row.phone,
                city=row.city,
                state=row.state,
                total_orders=row.total_orders,
                total_spent=row.total_spent,
                avg_order_value=row.avg_order_value,
                last_purchase_date=row.last_purchase_date,
                days_since_last_purchase=row.days_since_last_purchase,
                customer_segment=row.customer_segment
            )
            inactive_customers.append(customer)
            segments_count[row.customer_segment] += 1
            total_revenue_at_risk += float(row.total_spent)

        # Get total count without limit
        count_query = text(f"""
            WITH customer_totals AS (
                SELECT c.id, COUNT(s.id) as total_orders,
                       SUM(s.net_amount) as total_spent,
                       MAX(s.sale_date) as last_purchase_date
                FROM customers c
                INNER JOIN sales s ON c.id = s.customer_id
                WHERE s.payment_status = 'completed' AND c.is_active = true
                GROUP BY c.id
                HAVING COUNT(s.id) >= :min_orders
                   AND CURRENT_DATE - MAX(s.sale_date) >= :days_inactive
                   {min_spent_condition}
            )
            SELECT COUNT(*) as total_count FROM customer_totals
        """)

        count_result = await db.execute(count_query, {k: v for k, v in params.items() if k != 'limit'})
        total_inactive = count_result.scalar() or 0

        return InactiveCustomersResponse(
            data=inactive_customers,
            total_inactive_customers=total_inactive,
            analysis_criteria={
                "min_orders": min_orders,
                "days_inactive": days_inactive,
                "min_total_spent": min_total_spent,
                "limit_applied": limit
            },
            segments_summary={
                "segments_count": segments_count,
                "total_revenue_at_risk": total_revenue_at_risk,
                "avg_revenue_per_customer": total_revenue_at_risk / len(inactive_customers) if inactive_customers else 0
            }
        )

    except Exception as e:
        logger.error(
            f"Failed to retrieve inactive customers: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve inactive customers: {str(e)}"
        )


@router.get("/sales-trends",
            summary="Get sales trends with period comparison",
            response_model=SalesTrendsResponse,
            description="Returns daily revenue trends by channel comparing two periods")
async def get_sales_trends(
    current_start_date: Optional[date] = Query(
        None, description="Current period start date"),
    current_end_date: Optional[date] = Query(
        None, description="Current period end date"),
    compare_with_previous: bool = Query(
        True, description="Compare with previous period"),
    channel_filter: Optional[str] = Query(
        None, description="Filter by specific channel"),
    db: AsyncSession = Depends(get_db_read_only)
) -> SalesTrendsResponse:
    """
    Get sales trends analysis with period comparison.

    Analyzes daily revenue trends by sales channel and optionally
    compares with the previous period to identify growth patterns.
    """
    try:
        # Set default date range for current period
        if not current_end_date:
            current_end_date = date.today()
        if not current_start_date:
            current_start_date = current_end_date - \
                timedelta(days=30)  # 30 days default

        # Calculate previous period dates
        period_length = (current_end_date - current_start_date).days
        previous_end_date = current_start_date - timedelta(days=1)
        previous_start_date = previous_end_date - timedelta(days=period_length)

        # Build channel filter condition
        channel_condition = ""
        base_params = {}

        if channel_filter:
            channel_condition = "AND sc.channel_code ILIKE :channel_filter"
            base_params["channel_filter"] = f"%{channel_filter}%"

        # Query for current period trends
        current_query = text(f"""
            SELECT 
                s.sale_date as date,
                sc.channel_code,
                sc.name as channel_name,
                SUM(s.net_amount) as daily_revenue,
                COUNT(s.id) as daily_orders,
                AVG(s.net_amount) as avg_ticket_size
            FROM sales s
            INNER JOIN sales_channels sc ON s.channel_id = sc.id
            WHERE s.sale_date >= :start_date
              AND s.sale_date <= :end_date
              AND s.payment_status = 'completed'
              {channel_condition}
            GROUP BY s.sale_date, sc.channel_code, sc.name
            ORDER BY s.sale_date, sc.channel_code
        """)

        current_params = {
            **base_params,
            "start_date": current_start_date,
            "end_date": current_end_date
        }

        current_result = await db.execute(current_query, current_params)
        current_trends_data = current_result.fetchall()

        # Convert current period data
        current_trends = []
        for row in current_trends_data:
            trend = DailySalesTrend(
                date=row.date,
                channel_code=row.channel_code,
                channel_name=row.channel_name,
                daily_revenue=row.daily_revenue,
                daily_orders=row.daily_orders,
                avg_ticket_size=row.avg_ticket_size
            )
            current_trends.append(trend)

        # Query previous period if comparison is requested
        previous_trends = []
        period_comparison = None

        if compare_with_previous:
            previous_params = {
                **base_params,
                "start_date": previous_start_date,
                "end_date": previous_end_date
            }

            previous_result = await db.execute(current_query, previous_params)
            previous_trends_data = previous_result.fetchall()

            # Convert previous period data
            for row in previous_trends_data:
                trend = DailySalesTrend(
                    date=row.date,
                    channel_code=row.channel_code,
                    channel_name=row.channel_name,
                    daily_revenue=row.daily_revenue,
                    daily_orders=row.daily_orders,
                    avg_ticket_size=row.avg_ticket_size
                )
                previous_trends.append(trend)

            # Calculate period comparison metrics
            current_totals = {
                "total_revenue": sum(float(t.daily_revenue) for t in current_trends),
                "total_orders": sum(t.daily_orders for t in current_trends),
                "avg_daily_revenue": sum(float(t.daily_revenue) for t in current_trends) / len(current_trends) if current_trends else 0,
                "unique_channels": len(set(t.channel_code for t in current_trends))
            }

            previous_totals = {
                "total_revenue": sum(float(t.daily_revenue) for t in previous_trends),
                "total_orders": sum(t.daily_orders for t in previous_trends),
                "avg_daily_revenue": sum(float(t.daily_revenue) for t in previous_trends) / len(previous_trends) if previous_trends else 0,
                "unique_channels": len(set(t.channel_code for t in previous_trends))
            }

            # Calculate growth metrics
            revenue_growth = ((current_totals["total_revenue"] - previous_totals["total_revenue"]) /
                              previous_totals["total_revenue"] * 100) if previous_totals["total_revenue"] > 0 else 0
            orders_growth = ((current_totals["total_orders"] - previous_totals["total_orders"]) /
                             previous_totals["total_orders"] * 100) if previous_totals["total_orders"] > 0 else 0

            growth_metrics = {
                "revenue_growth_percent": round(revenue_growth, 2),
                "orders_growth_percent": round(orders_growth, 2),
                "revenue_difference": current_totals["total_revenue"] - previous_totals["total_revenue"],
                "orders_difference": current_totals["total_orders"] - previous_totals["total_orders"]
            }

            period_comparison = PeriodComparison(
                current_period=current_totals,
                previous_period=previous_totals,
                growth_metrics=growth_metrics
            )

        return SalesTrendsResponse(
            current_period_trends=current_trends,
            previous_period_trends=previous_trends,
            period_comparison=period_comparison,
            analysis_info={
                "current_period": f"{current_start_date.isoformat()} to {current_end_date.isoformat()}",
                "previous_period": f"{previous_start_date.isoformat()} to {previous_end_date.isoformat()}" if compare_with_previous else None,
                "period_length_days": period_length + 1,
                "channel_filter": channel_filter,
                "comparison_enabled": compare_with_previous
            }
        )

    except Exception as e:
        logger.error(f"Failed to retrieve sales trends: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve sales trends: {str(e)}"
        )
