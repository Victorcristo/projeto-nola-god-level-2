"""
Health check router for API monitoring and status verification.

This module provides endpoints for checking the health status of the API
and its dependencies (database, external services, etc.).
"""

import logging
from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.db.connection import database
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", summary="Health Check")
async def health_check() -> Dict[str, Any]:
    """
    Check the health status of the API and its dependencies.

    Returns:
        dict: Health status information including:
            - status: Overall health status
            - timestamp: Current timestamp
            - version: API version
            - database: Database connection status
            - uptime: Service uptime information
    """
    try:
        # Check database health
        db_healthy = await database.health_check()

        # Determine overall status
        overall_status = "healthy" if db_healthy else "unhealthy"

        health_data = {
            "status": overall_status,
            "timestamp": datetime.utcnow().isoformat(),
            "version": settings.VERSION,
            "service": settings.PROJECT_NAME,
            "environment": "development" if settings.DEBUG else "production",
            "checks": {
                "database": {
                    "status": "healthy" if db_healthy else "unhealthy",
                    "connection_pool": "available" if database.pool else "unavailable"
                }
            }
        }

        # If unhealthy, return 503 status
        if overall_status == "unhealthy":
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content=health_data
            )

        return health_data

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        error_response = {
            "status": "error",
            "timestamp": datetime.utcnow().isoformat(),
            "version": settings.VERSION,
            "service": settings.PROJECT_NAME,
            "error": str(e),
            "checks": {
                "database": {
                    "status": "error",
                    "error": str(e)
                }
            }
        }

        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=error_response
        )


@router.get("/health/database", summary="Database Health Check")
async def database_health_check() -> Dict[str, Any]:
    """
    Specific database health check endpoint.

    Returns:
        dict: Database-specific health information
    """
    try:
        db_healthy = await database.health_check()

        if not db_healthy:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database is not healthy"
            )

        # Get additional database info
        db_info = await database.execute_one(
            "SELECT version() as version, current_database() as database, current_user as user"
        )

        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "connection_pool": {
                "available": database.pool is not None,
                "min_size": 5 if database.pool else 0,
                "max_size": 20 if database.pool else 0
            },
            "database_info": db_info or {}
        }

    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database health check failed: {str(e)}"
        )


@router.get("/health/quick", summary="Quick Health Check")
async def quick_health_check() -> Dict[str, str]:
    """
    Quick health check endpoint for load balancers.

    Returns:
        dict: Simple status response
    """
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat()
    }
