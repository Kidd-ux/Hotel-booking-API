import pytest
import models
import httpx
from main import app
from config import settings
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from database import Base, get_session
from models.rooms import Room


@pytest.fixture
async def engine():
    engine = create_async_engine(settings.TEST_DATABASE_URL)
    yield engine
    await engine.dispose()


@pytest.fixture
async def prepare_database(engine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client(prepare_database, engine):
    test_async_sessionmaker = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_session():
        async with test_async_sessionmaker() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client
    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.fixture
async def guest_headers(client):
    reg = await client.post(
        "/register", json={"email": "test@gmail.com", "password": "password"}
    )
    assert reg.status_code == 201

    login = await client.post(
        "/login", json={"email": "test@gmail.com", "password": "password"}
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def other_guest_headers(client):
    reg = await client.post(
        "/register", json={"email": "other@gmail.com", "password": "password"}
    )
    assert reg.status_code == 201

    login = await client.post(
        "/login", json={"email": "other@gmail.com", "password": "password"}
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def room(engine, prepare_database):
    test_async_sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    async with test_async_sessionmaker() as session:
        room = Room(number=1, capacity=2, price_per_night=1000)
        session.add(room)
        await session.commit()
        yield room
