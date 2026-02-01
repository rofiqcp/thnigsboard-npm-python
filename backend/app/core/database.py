"""
Database Configuration and Session Management
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import event
from typing import AsyncGenerator

from app.core.config import settings


# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Create timescale engine for time series data
timescale_engine = create_async_engine(
    settings.TIMESCALE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Session factories
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

AsyncTimescaleSession = async_sessionmaker(
    timescale_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


class TimescaleBase(DeclarativeBase):
    """Base class for timescale models"""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_timescale_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get timescale database session"""
    async with AsyncTimescaleSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database - create tables"""
    from app.models import tenant, user, device, asset, alarm, rule_chain, relation, dashboard
    from app.models.timeseries import TsKvEntry, TsKvLatest
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with timescale_engine.begin() as conn:
        await conn.run_sync(TimescaleBase.metadata.create_all)
        # Create hypertable for time series data
        await conn.execute(
            """
            SELECT create_hypertable('ts_kv', 'ts', 
                chunk_time_interval => INTERVAL '1 day',
                if_not_exists => TRUE);
            """
        )


async def close_db():
    """Close database connections"""
    await engine.dispose()
    await timescale_engine.dispose()
