import os
import sys
import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

# Ensure app is importable
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Test-safe environment
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["REDIS_HOST"] = "disabled"

from main import app


# -----------------------------
# HTTP ASYNC CLIENT (API tests)
# -----------------------------
@pytest.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:
        yield client


# -----------------------------
# SYNC CLIENT (WebSocket tests)
# -----------------------------
@pytest.fixture
def sync_client():
    with TestClient(app) as client:
        yield client
