import pytest
from fastapi.testclient import TestClient
from main import app


def test_websocket_connect():
    client = TestClient(app)

    with client.websocket_connect("/ws/sentiment") as websocket:
        data = websocket.receive_json()
        assert "total_posts" in data
        assert "sentiments" in data
        assert "emotions" in data
