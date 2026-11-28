from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from app.core.config import settings

# Purpose: Manage async SQLAlchemy engine and session factory for request scopes.
# Input: DATABASE_URL from validated Settings.
# Steps:
# 1. Create async engine with pre-ping pool health checks.
# 2. Configure async_sessionmaker with expire_on_commit=False for async safety.
# 3. Yield an AsyncSession per request and close cleanly.
# Output: AsyncSession generator for FastAPI dependencies.
# Errors: Propagates SQLAlchemy connection/session errors to caller/handler.

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session