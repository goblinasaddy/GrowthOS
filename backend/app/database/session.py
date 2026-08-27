import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import settings
from app.database.models import Base

logger = logging.getLogger("growthos.database")

def get_engine():
    """
    Returns an async SQLAlchemy engine.
    If PostgreSQL is unreachable or USE_SQLITE_FALLBACK is active, uses SQLite.
    """
    db_url = settings.DATABASE_URL
    if settings.USE_SQLITE_FALLBACK:
        # Default to SQLite for local development & testing reliability when Postgres Docker is offline
        db_url = settings.SQLITE_FALLBACK_URL

    try:
        if "sqlite" in db_url:
            return create_async_engine(db_url, echo=False, future=True)
        else:
            return create_async_engine(db_url, echo=False, future=True, pool_pre_ping=True)
    except Exception as e:
        logger.warning(f"Engine creation failed for {db_url}: {e}. Falling back to SQLite.")
        return create_async_engine(settings.SQLITE_FALLBACK_URL, echo=False, future=True)

engine = get_engine()
async_session_maker = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
)

async def init_db():
    """Initialize database tables"""
    global engine, async_session_maker
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info(f"Database initialized with URL: {engine.url.render_as_string(hide_password=True)}")
    except Exception as e:
        logger.warning(f"Database initialization failed: {e}. Switching to SQLite fallback engine...")
        engine = create_async_engine(settings.SQLITE_FALLBACK_URL, echo=False, future=True)
        async_session_maker = async_sessionmaker(
            engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
        )
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("SQLite fallback database initialized.")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
