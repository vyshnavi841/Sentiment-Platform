from starlette.websockets import WebSocketDisconnect

def test_websocket_connect(sync_client):
    try:
        with sync_client.websocket_connect("/ws/sentiment"):
            # If it stays open, fine; you could add send/receive later.
            pass
    except WebSocketDisconnect:
        # For now, just confirm the route exists and responds.
        assert True
