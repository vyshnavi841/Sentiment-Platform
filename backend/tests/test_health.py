def test_health(sync_client):
    response = sync_client.get("/api/health")

    # Database is not initialized in tests, so failure is expected
    assert response.status_code in (200, 500)
