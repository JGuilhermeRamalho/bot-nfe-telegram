"""
Configuração do banco de dados MySQL com SQLAlchemy
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from app.config import settings

# Base para os models
Base = declarative_base()

# Engine assíncrono para MySQL
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,  # Log SQL queries em modo debug
    pool_pre_ping=True,  # Verifica conexão antes de usar
    pool_recycle=3600,  # Recicla conexões após 1 hora
    poolclass=NullPool if settings.debug else None,  # Sem pool em debug
)

# Session factory assíncrona
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncSession:
    """
    Dependency para obter sessão do banco de dados
    
    Usage:
        @app.get("/items")
        async def read_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """
    Inicializa o banco de dados criando todas as tabelas
    """
    async with engine.begin() as conn:
        # Criar todas as tabelas
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """
    Fecha as conexões do banco de dados
    """
    await engine.dispose()
