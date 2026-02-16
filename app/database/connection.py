"""Async SQLite database connection management."""
import aiosqlite
import logging
from pathlib import Path
from app.config import settings
from app.database.models import CREATE_EXPENSES_TABLE, CREATE_INDEXES

logger = logging.getLogger(__name__)


class Database:
    """Async SQLite database manager."""

    def __init__(self):
        self.db_path = settings.DATABASE_PATH
        self._connection = None

    async def connect(self):
        """Initialize database connection and create tables."""
        # Ensure data directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self._connection = await aiosqlite.connect(self.db_path)
        self._connection.row_factory = aiosqlite.Row

        # Create table and indexes
        await self._connection.execute(CREATE_EXPENSES_TABLE)
        for index_sql in CREATE_INDEXES:
            await self._connection.execute(index_sql)
        await self._connection.commit()

        logger.info(f"Database initialized at {self.db_path}")

    async def close(self):
        """Close database connection."""
        if self._connection:
            await self._connection.close()
            logger.info("Database connection closed")

    async def execute(self, query: str, params: tuple = ()):
        """Execute a query and return cursor."""
        return await self._connection.execute(query, params)

    async def fetch_one(self, query: str, params: tuple = ()):
        """Execute query and fetch one result."""
        cursor = await self.execute(query, params)
        return await cursor.fetchone()

    async def fetch_all(self, query: str, params: tuple = ()):
        """Execute query and fetch all results."""
        cursor = await self.execute(query, params)
        return await cursor.fetchall()

    async def commit(self):
        """Commit current transaction."""
        await self._connection.commit()


# Global database instance
db = Database()
