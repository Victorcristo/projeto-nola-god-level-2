"""
Example of how to use the new SQLAlchemy + asyncpg implementation
with FastAPI dependency injection.

This file demonstrates different patterns for using the database
connection with the get_db() dependency function.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select, func
from sqlalchemy.orm import selectinload

from app.db.connection import get_db, get_db_read_only, get_session
from app.models.database_models import Store, Sale, StoreRepository

router = APIRouter()


# Example 1: Using get_db() dependency with raw SQL
@router.get("/stores/raw-sql", summary="Get stores using raw SQL")
async def get_stores_raw_sql(
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Example using raw SQL with SQLAlchemy text()."""
    try:
        # Execute raw SQL query
        query = text("""
            SELECT id, store_code, name, city, state, created_at
            FROM stores
            ORDER BY created_at DESC
            LIMIT :limit
        """)

        result = await db.execute(query, {"limit": limit})
        stores = [dict(row._mapping) for row in result.fetchall()]

        # Get total count
        count_query = text("SELECT COUNT(*) FROM stores")
        count_result = await db.execute(count_query)
        total = count_result.scalar()

        return {
            "data": stores,
            "total": total,
            "method": "raw_sql"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stores: {str(e)}"
        )


# Example 2: Using get_db() dependency with ORM
@router.get("/stores/orm", summary="Get stores using SQLAlchemy ORM")
async def get_stores_orm(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Example using SQLAlchemy ORM models."""
    try:
        # Query using ORM
        query = select(Store).offset(skip).limit(
            limit).order_by(Store.created_at.desc())
        result = await db.execute(query)
        stores = result.scalars().all()

        # Get total count
        count_query = select(func.count(Store.id))
        count_result = await db.execute(count_query)
        total = count_result.scalar()

        # Convert to dict for response
        stores_data = [
            {
                "id": store.id,
                "store_code": store.store_code,
                "name": store.name,
                "city": store.city,
                "state": store.state,
                "created_at": store.created_at.isoformat()
            }
            for store in stores
        ]

        return {
            "data": stores_data,
            "total": total,
            "skip": skip,
            "limit": limit,
            "method": "orm"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stores: {str(e)}"
        )


# Example 3: Using repository pattern
@router.get("/stores/repository", summary="Get stores using Repository pattern")
async def get_stores_repository(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Example using Repository pattern."""
    try:
        # Use repository
        store_repo = StoreRepository(db)
        stores = await store_repo.get_all(skip=skip, limit=limit)
        total = await store_repo.count()

        # Convert to dict for response
        stores_data = [
            {
                "id": store.id,
                "store_code": store.store_code,
                "name": store.name,
                "city": store.city,
                "state": store.state,
                "manager_name": store.manager_name,
                "created_at": store.created_at.isoformat()
            }
            for store in stores
        ]

        return {
            "data": stores_data,
            "total": total,
            "skip": skip,
            "limit": limit,
            "method": "repository"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stores: {str(e)}"
        )


# Example 4: Using read-only dependency
@router.get("/stores/analytics", summary="Get store analytics (read-only)")
async def get_store_analytics(
    db: AsyncSession = Depends(get_db_read_only)
) -> dict:
    """Example using read-only database session."""
    try:
        # Analytics query using ORM with joins
        query = select(
            Store.id,
            Store.name,
            Store.city,
            Store.state,
            func.count(Sale.id).label('total_sales'),
            func.sum(Sale.net_amount).label('total_revenue'),
            func.avg(Sale.net_amount).label('avg_ticket')
        ).select_from(
            Store
        ).outerjoin(
            Sale, Store.id == Sale.store_id
        ).where(
            Sale.payment_status == 'completed'
        ).group_by(
            Store.id, Store.name, Store.city, Store.state
        ).order_by(
            func.sum(Sale.net_amount).desc().nullslast()
        ).limit(10)

        result = await db.execute(query)
        analytics = [dict(row._mapping) for row in result.fetchall()]

        return {
            "data": analytics,
            "method": "read_only_analytics"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve analytics: {str(e)}"
        )


# Example 5: Using manual session management
@router.get("/stores/manual-session", summary="Get stores with manual session")
async def get_stores_manual_session() -> dict:
    """Example using manual session management."""
    try:
        # Use manual session management
        async with get_session() as db:
            query = select(Store).limit(5)
            result = await db.execute(query)
            stores = result.scalars().all()

            stores_data = [
                {
                    "id": store.id,
                    "store_code": store.store_code,
                    "name": store.name
                }
                for store in stores
            ]

            # Session is automatically committed/rolled back
            return {
                "data": stores_data,
                "method": "manual_session"
            }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stores: {str(e)}"
        )


# Example 6: Creating new records
@router.post("/stores/example", summary="Create example store")
async def create_example_store(
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Example of creating a new store record."""
    try:
        # Check if example store already exists
        existing = await db.execute(
            select(Store).where(Store.store_code == "EXAMPLE")
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Example store already exists"
            )

        # Create new store using ORM
        new_store = Store(
            store_code="EXAMPLE",
            name="Example Store",
            city="São Paulo",
            state="SP",
            country="Brazil",
            manager_name="Example Manager",
            phone="(11) 99999-9999",
            email="example@store.com"
        )

        db.add(new_store)
        await db.flush()  # To get the ID before commit

        # The session will be automatically committed by the dependency

        return {
            "message": "Store created successfully",
            "store": {
                "id": new_store.id,
                "store_code": new_store.store_code,
                "name": new_store.name,
                "created_at": new_store.created_at.isoformat()
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        # Session will be automatically rolled back by the dependency
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create store: {str(e)}"
        )


# Example 7: Complex query with relationships
@router.get("/stores/{store_id}/sales-summary", summary="Get store sales summary")
async def get_store_sales_summary(
    store_id: int,
    db: AsyncSession = Depends(get_db_read_only)
) -> dict:
    """Example of complex query with relationships."""
    try:
        # Check if store exists
        store_query = select(Store).where(Store.id == store_id)
        store_result = await db.execute(store_query)
        store = store_result.scalar_one_or_none()

        if not store:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Store with ID {store_id} not found"
            )

        # Get sales summary for the store
        sales_query = select(
            func.count(Sale.id).label('total_transactions'),
            func.sum(Sale.net_amount).label('total_revenue'),
            func.avg(Sale.net_amount).label('avg_ticket_size'),
            func.min(Sale.sale_date).label('first_sale_date'),
            func.max(Sale.sale_date).label('last_sale_date')
        ).where(
            Sale.store_id == store_id,
            Sale.payment_status == 'completed'
        )

        sales_result = await db.execute(sales_query)
        sales_summary = sales_result.fetchone()

        return {
            "store": {
                "id": store.id,
                "store_code": store.store_code,
                "name": store.name,
                "city": store.city,
                "state": store.state
            },
            "sales_summary": dict(sales_summary._mapping) if sales_summary else {},
            "method": "complex_relationships"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve store sales summary: {str(e)}"
        )
