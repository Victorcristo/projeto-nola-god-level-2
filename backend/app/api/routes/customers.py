"""
Customer-related API endpoints.

This module provides CRUD operations for customers including
listing, searching, and customer analytics.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Query
from app.db.connection import database

router = APIRouter()


@router.get("/", summary="List all customers")
async def get_customers(
    skip: int = Query(0, ge=0, description="Number of customers to skip"),
    limit: int = Query(100, ge=1, le=1000,
                       description="Number of customers to return"),
    city: Optional[str] = Query(None, description="Filter by city"),
    state: Optional[str] = Query(None, description="Filter by state"),
    search: Optional[str] = Query(
        None, description="Search in customer name or email")
) -> dict:
    """Get a list of all customers with pagination and filters."""
    try:
        # Build WHERE clause based on filters
        where_conditions = ["is_active = true"]
        params = []

        if city:
            where_conditions.append(f"city ILIKE ${len(params) + 1}")
            params.append(f"%{city}%")

        if state:
            where_conditions.append(f"state ILIKE ${len(params) + 1}")
            params.append(f"%{state}%")

        if search:
            where_conditions.append(
                f"(first_name ILIKE ${len(params) + 1} OR last_name ILIKE ${len(params) + 1} OR email ILIKE ${len(params) + 1})")
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

        where_clause = " AND ".join(where_conditions)

        # Get total count
        count_query = f"SELECT COUNT(*) FROM customers WHERE {where_clause}"
        total = await database.execute_one(count_query, *params)
        total_count = total['count'] if total else 0

        # Get customers with pagination
        params.extend([limit, skip])
        query = f"""
            SELECT id, customer_code, first_name, last_name, email, phone,
                   date_of_birth, gender, address, city, state, postal_code,
                   registration_date, is_active, created_at, updated_at
            FROM customers
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${len(params) - 1} OFFSET ${len(params)}
        """

        customers = await database.execute_query(query, *params)

        return {
            "data": [dict(customer) for customer in customers],
            "total": total_count,
            "skip": skip,
            "limit": limit,
            "filters": {
                "city": city,
                "state": state,
                "search": search
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve customers: {str(e)}"
        )


@router.get("/{customer_id}/sales", summary="Get customer sales history")
async def get_customer_sales(
    customer_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500)
) -> dict:
    """Get sales history for a specific customer."""
    try:
        # Check if customer exists
        customer_query = "SELECT id, first_name, last_name FROM customers WHERE id = $1"
        customer = await database.execute_one(customer_query, customer_id)

        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )

        # Get customer sales
        query = """
            SELECT s.id, s.sale_code, s.sale_date, s.total_amount, s.net_amount,
                   s.payment_method, s.payment_status, st.name as store_name
            FROM sales s
            LEFT JOIN stores st ON s.store_id = st.id
            WHERE s.customer_id = $1
            ORDER BY s.sale_date DESC
            LIMIT $2 OFFSET $3
        """

        sales = await database.execute_query(query, customer_id, limit, skip)

        # Get sales summary for this customer
        summary_query = """
            SELECT COUNT(*) as total_orders,
                   SUM(net_amount) as total_spent,
                   AVG(net_amount) as avg_order_value,
                   MAX(sale_date) as last_purchase_date
            FROM sales
            WHERE customer_id = $1 AND payment_status = 'completed'
        """

        summary = await database.execute_one(summary_query, customer_id)

        return {
            "customer": dict(customer),
            "sales_summary": dict(summary) if summary else {},
            "sales": [dict(sale) for sale in sales],
            "pagination": {
                "skip": skip,
                "limit": limit
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve customer sales: {str(e)}"
        )
