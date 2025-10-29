"""
Database connection and session management.

This module handles database connectivity using SQLAlchemy with asyncpg
and provides session management and dependency injection.
"""

import logging
from typing import AsyncGenerator, Optional
from contextlib import asynccontextmanager

from sqlalchemy import MetaData, text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
    AsyncEngine
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool

from app.core.config import settings

logger = logging.getLogger(__name__)

# SQLAlchemy setup
Base = declarative_base()
metadata = MetaData()

# Database engine and session
engine: Optional[AsyncEngine] = None
async_session_maker: Optional[async_sessionmaker] = None


class Database:
    """Database connection manager with SQLAlchemy and asyncpg."""

    def __init__(self):
        self.engine: Optional[AsyncEngine] = None
        self.session_maker: Optional[async_sessionmaker] = None

    async def connect(self) -> None:
        """Create database engine and session maker."""
        try:
            # Create async engine
            self.engine = create_async_engine(
                settings.ASYNC_DATABASE_URL,
                echo=settings.DEBUG,  # Log SQL queries in debug mode
                echo_pool=settings.DEBUG,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600,  # Recycle connections after 1 hour
                # No pooling in debug for easier debugging
                poolclass=NullPool if settings.DEBUG else None,
                connect_args={
                    "server_settings": {
                        "application_name": "nola_api",
                        "timezone": "UTC",
                    }
                }
            )

            # Create session maker
            self.session_maker = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=True,
                autocommit=False
            )

            # Test connection
            async with self.engine.begin() as conn:
                await conn.execute(text("SELECT 1"))

            logger.info(
                "✅ Database engine and session maker created successfully")

            # Set global variables
            global engine, async_session_maker
            engine = self.engine
            async_session_maker = self.session_maker

        except Exception as e:
            logger.error(f"❌ Failed to create database engine: {e}")
            raise

    async def disconnect(self) -> None:
        """Close database engine."""
        if self.engine:
            await self.engine.dispose()
            logger.info("✅ Database engine disposed")

            # Clear global variables
            global engine, async_session_maker
            engine = None
            async_session_maker = None

    async def health_check(self) -> bool:
        """Check if database is healthy."""
        try:
            if not self.engine:
                return False

            async with self.engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get a database session context manager."""
        if not self.session_maker:
            raise RuntimeError(
                "Database not initialized. Call connect() first.")

        async with self.session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def execute_query(self, query: str, *args) -> list:
        """Execute a query and return results (for backward compatibility)."""
        async with self.get_session() as session:
            result = await session.execute(text(query), args)
            return [dict(row._mapping) for row in result.fetchall()]

    async def execute_one(self, query: str, *args) -> Optional[dict]:
        """Execute a query and return one result (for backward compatibility)."""
        async with self.get_session() as session:
            result = await session.execute(text(query), args)
            row = result.fetchone()
            return dict(row._mapping) if row else None

    async def execute_command(self, query: str, *args) -> str:
        """Execute a command (INSERT, UPDATE, DELETE) and return status."""
        async with self.get_session() as session:
            result = await session.execute(text(query), args)
            await session.commit()
            return f"Affected rows: {result.rowcount}"


# Global database instance
database = Database()


# Dependency injection function
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get database session for FastAPI endpoints.

    Usage:
        @app.get("/endpoint")
        async def my_endpoint(db: AsyncSession = Depends(get_db)):
            # Use db session here
            result = await db.execute(select(MyModel))
            return result.scalars().all()
    """
    if not async_session_maker:
        raise RuntimeError(
            "Database not initialized. Call database.connect() first.")

    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Alternative dependency for read-only operations
async def get_db_read_only() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get read-only database session.

    This session automatically rolls back any changes, making it safe
    for read-only operations and preventing accidental writes.
    """
    if not async_session_maker:
        raise RuntimeError(
            "Database not initialized. Call database.connect() first.")

    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.rollback()  # Always rollback for read-only
            await session.close()


# Utility functions for manual session management
async def create_session() -> AsyncSession:
    """Create a new database session (manual management)."""
    if not async_session_maker:
        raise RuntimeError(
            "Database not initialized. Call database.connect() first.")

    return async_session_maker()


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Get a database session with automatic transaction management."""
    session = await create_session()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
