def test_health_endpoint(sync_client):
    response = sync_client.get("/api/health")
    assert response.status_code == 200
    assert "status" in response.json()


def test_distribution_endpoint(sync_client):
    response = sync_client.get("/api/sentiment/distribution?period=day")
    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_posts_endpoint(sync_client):
    response = sync_client.get("/api/posts")
    assert response.status_code == 200
