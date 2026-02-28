"""Database engine and session management."""
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from config import settings


# Async engine (for FastAPI async endpoints)
async_engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
AsyncSessionLocal = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)

# Sync engine (for ML training, data loading)
sync_engine = create_engine(settings.SYNC_DATABASE_URL, echo=False)
SyncSessionLocal = sessionmaker(bind=sync_engine)


class Base(DeclarativeBase):
    pass


async def get_db():
    """Dependency: async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_sync_db():
    """Get a synchronous database session."""
    db = SyncSessionLocal()
    try:
        return db
    except Exception:
        db.close()
        raise


async def init_db():
    """Create all tables."""
    async with async_engine.begin() as conn:
        from models import Stock, Trade  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)
