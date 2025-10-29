"""
Store-related API endpoints.

This module provides CRUD operations for stores including
listing, creating, updating, and deleting store records.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Query
from app.db.connection import database

router = APIRouter()


@router.get("/", summary="List all stores")
async def get_stores(
    skip: int = Query(0, ge=0, description="Number of stores to skip"),
    limit: int = Query(100, ge=1, le=1000,
                       description="Number of stores to return")
) -> dict:
    """Get a list of all stores with pagination."""
    try:
        # Get total count
        count_query = "SELECT COUNT(*) FROM stores WHERE 1=1"
        total = await database.execute_one(count_query)
        total_count = total['count'] if total else 0

        # Get stores with pagination
        query = """
            SELECT id, store_code, name, address, city, state, country,
                   manager_name, phone, email, created_at, updated_at
            FROM stores
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
        """

        stores = await database.execute_query(query, limit, skip)

        return {
            "data": [dict(store) for store in stores],
            "total": total_count,
            "skip": skip,
            "limit": limit
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stores: {str(e)}"
        )


@router.get("/{store_id}", summary="Get store by ID")
async def get_store(store_id: int) -> dict:
    """Get a specific store by ID."""
    try:
        query = """
            SELECT id, store_code, name, address, city, state, country,
                   manager_name, phone, email, created_at, updated_at
            FROM stores
            WHERE id = $1
        """

        store = await database.execute_one(query, store_id)

        if not store:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Store with ID {store_id} not found"
            )

        return {"data": store}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve store: {str(e)}"
        )
