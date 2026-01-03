def test_distribution_endpoint(sync_client):
    response = sync_client.get("/api/sentiment/distribution")
    assert response.status_code == 200
