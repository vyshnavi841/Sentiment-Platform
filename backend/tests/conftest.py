import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import pytest_asyncio
from httpx import AsyncClient, ASGITransport
import asyncio

# Set test database BEFORE importing app
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///C:/Users/vyshn/sentiment-platform/backend/test.db"
os.environ["REDIS_HOST"] = "disabled"

from main import app
from models.database import engine, Base


# Create tables once for all tests
async def _create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(_create_tables())


@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
