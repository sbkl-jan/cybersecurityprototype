import logging
import time
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
from app.core.config import settings

logger = logging.getLogger(__name__)

# --- PostgreSQL Configuration ---
postgres_engine = create_async_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    pool_pre_ping=True,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=postgres_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting PostgreSQL async session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# --- MongoDB Configuration ---
mongo_client = AsyncIOMotorClient(
    settings.MONGODB_URI,
    serverSelectionTimeoutMS=2000
)
mongo_db = mongo_client[settings.MONGODB_DB]

async def get_mongo_db() -> AsyncGenerator:
    """Dependency for getting MongoDB database database instance."""
    yield mongo_db


# --- Redis Configuration ---
redis_client = aioredis.from_url(
    settings.REDIS_URI,
    encoding="utf-8",
    decode_responses=True,
    socket_timeout=2.0
)

async def get_redis() -> AsyncGenerator[aioredis.Redis, None]:
    """Dependency for getting Redis client session."""
    yield redis_client


# --- Health Connection Checks ---
async def check_postgres_connection() -> tuple[bool, float]:
    """Verify PostgreSQL connectivity and return status and latency in ms."""
    start_time = time.perf_counter()
    try:
        async with AsyncSessionLocal() as session:
            # Simple select query to test connection
            from sqlalchemy import text
            await session.execute(text("SELECT 1"))
            latency = (time.perf_counter() - start_time) * 1000
            return True, round(latency, 2)
    except Exception as e:
        logger.error(f"PostgreSQL connection health check failed: {e}")
        return False, 0.0

async def check_mongodb_connection() -> tuple[bool, float]:
    """Verify MongoDB connectivity and return status and latency in ms."""
    start_time = time.perf_counter()
    try:
        # Perform admin command to check connection
        await mongo_client.admin.command('ping')
        latency = (time.perf_counter() - start_time) * 1000
        return True, round(latency, 2)
    except Exception as e:
        logger.error(f"MongoDB connection health check failed: {e}")
        return False, 0.0

async def check_redis_connection() -> tuple[bool, float]:
    """Verify Redis connectivity and return status and latency in ms."""
    start_time = time.perf_counter()
    try:
        await redis_client.ping()
        latency = (time.perf_counter() - start_time) * 1000
        return True, round(latency, 2)
    except Exception as e:
        logger.error(f"Redis connection health check failed: {e}")
        return False, 0.0
