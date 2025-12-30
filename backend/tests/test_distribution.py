import pytest

@pytest.mark.asyncio
async def test_distribution_endpoint(async_client):
    response = await async_client.get("/api/sentiment/distribution?hours=24")
    assert response.status_code == 200

    data = response.json()
    assert "distribution" in data
    assert "total" in data
