import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import (
    check_postgres_connection,
    check_mongodb_connection,
    check_redis_connection,
    postgres_engine,
    redis_client,
    mongo_client
)

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    logger.info("Starting up SentinelAI backend API services...")
    # Verify connections on startup
    pg_ok, _ = await check_postgres_connection()
    mongo_ok, _ = await check_mongodb_connection()
    redis_ok, _ = await check_redis_connection()
    logger.info(f"Database status - PostgreSQL: {pg_ok}, MongoDB: {mongo_ok}, Redis: {redis_ok}")
    
    yield
    
    # Shutdown actions
    logger.info("Shutting down SentinelAI backend API services...")
    # Close connection pools
    await postgres_engine.dispose()
    await redis_client.close()
    mongo_client.close()
    logger.info("Cleaned up database connection pools.")

# FastAPI Initialization
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-Driven Cyber Resilience Platform for Critical National Infrastructure",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS configuration
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/", tags=["General"])
async def root():
    return {
        "message": "Welcome to SentinelAI - CNI Cyber Resilience API Dashboard",
        "version": "1.0.0",
        "docs_url": "/docs"
    }

@app.get("/health", tags=["Monitoring"])
async def health_check():
    """
    Perform system health checks.
    Queries database connectivity to PostgreSQL, MongoDB, and Redis.
    """
    # Query databases in parallel
    pg_task = check_postgres_connection()
    mongo_task = check_mongodb_connection()
    redis_task = check_redis_connection()
    
    pg_res, mongo_res, redis_res = await asyncio.gather(pg_task, mongo_task, redis_task)
    
    pg_ok, pg_latency = pg_res
    mongo_ok, mongo_latency = mongo_res
    redis_ok, redis_latency = redis_res
    
    system_healthy = pg_ok and mongo_ok and redis_ok
    
    response_payload = {
        "status": "healthy" if system_healthy else "unhealthy",
        "environment": settings.ENVIRONMENT,
        "services": {
            "postgres": {
                "status": "online" if pg_ok else "offline",
                "latency_ms": pg_latency if pg_ok else None
            },
            "mongodb": {
                "status": "online" if mongo_ok else "offline",
                "latency_ms": mongo_latency if mongo_ok else None
            },
            "redis": {
                "status": "online" if redis_ok else "offline",
                "latency_ms": redis_latency if redis_ok else None
            }
        }
    }
    
    status_code = status.HTTP_200_OK if system_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(content=response_payload, status_code=status_code)
