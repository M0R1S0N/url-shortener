import pytest
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import Base
from app.main import app
from httpx import AsyncClient

# Для тестовой базы данных используем SQLite (в памяти)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture(scope="function")
async def client():
    # Создаем тестовую базу данных
    engine = create_async_engine(TEST_DATABASE_URL, echo=True)
    
    # Создаем таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Создаем сессию
    async_session_maker = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    # Переопределяем зависимость get_db
    async def override_get_db():
        async with async_session_maker() as session:
            yield session
    
    app.dependency_overrides[app.models.database.get_db] = override_get_db
    
    # Создаем клиент
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c
    
    # Очищаем после теста
    app.dependency_overrides.clear()
    
    # Удаляем таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)