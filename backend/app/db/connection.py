"""
Database connection and session management.

This module handles database connectivity using asyncpg for async operations
and provides connection pooling and session management.
"""

import logging
from typing import Optional
import asyncpg
from asyncpg import Connection, Pool

from app.core.config import settings

logger = logging.getLogger(__name__)


class Database:
    """Database connection manager with connection pooling."""

    def __init__(self):
        self.pool: Optional[Pool] = None
        self._connection: Optional[Connection] = None

    async def connect(self) -> None:
        """Create database connection pool."""
        try:
            self.pool = await asyncpg.create_pool(
                host=settings.POSTGRES_HOST,
                port=settings.POSTGRES_PORT,
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD,
                database=settings.POSTGRES_DB,
                min_size=5,
                max_size=20,
                command_timeout=60,
                server_settings={
                    'application_name': 'nola_api',
                    'timezone': 'UTC'
                }
            )
            logger.info("✅ Database connection pool created successfully")

            # Test connection
            async with self.pool.acquire() as connection:
                await connection.execute('SELECT 1')
                logger.info("✅ Database connection test successful")

        except Exception as e:
            logger.error(f"❌ Failed to create database connection pool: {e}")
            raise

    async def disconnect(self) -> None:
        """Close database connection pool."""
        if self.pool:
            await self.pool.close()
            logger.info("✅ Database connection pool closed")

    async def get_connection(self) -> Connection:
        """Get a connection from the pool."""
        if not self.pool:
            raise RuntimeError("Database pool not initialized")
        return await self.pool.acquire()

    async def release_connection(self, connection: Connection) -> None:
        """Release a connection back to the pool."""
        if self.pool:
            await self.pool.release(connection)

    async def execute_query(self, query: str, *args) -> list:
        """Execute a query and return results."""
        async with self.pool.acquire() as connection:
            return await connection.fetch(query, *args)

    async def execute_one(self, query: str, *args) -> Optional[dict]:
        """Execute a query and return one result."""
        async with self.pool.acquire() as connection:
            result = await connection.fetchrow(query, *args)
            return dict(result) if result else None

    async def execute_command(self, query: str, *args) -> str:
        """Execute a command (INSERT, UPDATE, DELETE) and return status."""
        async with self.pool.acquire() as connection:
            return await connection.execute(query, *args)

    async def health_check(self) -> bool:
        """Check if database is healthy."""
        try:
            if not self.pool:
                return False

            async with self.pool.acquire() as connection:
                await connection.execute('SELECT 1')
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False


# Global database instance
database = Database()
