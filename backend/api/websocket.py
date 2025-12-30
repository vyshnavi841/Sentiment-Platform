from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
import asyncio
from datetime import datetime, timedelta
from sqlalchemy import select, func

from models.database import AsyncSessionLocal
from models.models import SocialMediaPost, SentimentAnalysis

router = APIRouter()
connections: set[WebSocket] = set()


# =====================================================
# WebSocket Endpoint
# =====================================================
@router.websocket("/ws/sentiment")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connections.add(websocket)

    # Connection confirmation (MANDATORY)
    await websocket.send_text(json.dumps({
        "type": "connected",
        "message": "Connected to sentiment stream",
        "timestamp": datetime.utcnow().isoformat()
    }))

    try:
        while True:
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass
    finally:
        connections.discard(websocket)


# =====================================================
# Broadcast New Post (called by worker/backend)
# =====================================================
async def broadcast_new_post(post: dict):
    message = {
        "type": "new_post",
        "data": post,
        "timestamp": datetime.utcnow().isoformat()
    }

    for ws in list(connections):
        try:
            await ws.send_text(json.dumps(message))
        except Exception:
            connections.discard(ws)


# =====================================================
# Periodic Metrics Broadcaster (30s)
# =====================================================
async def metrics_broadcast_loop():
    while True:
        await asyncio.sleep(30)
        payload = await build_metrics_payload()

        message = {
            "type": "metrics_update",
            "data": payload,
            "timestamp": datetime.utcnow().isoformat()
        }

        for ws in list(connections):
            try:
                await ws.send_text(json.dumps(message))
            except Exception:
                connections.discard(ws)


# =====================================================
# Metrics Builder
# =====================================================
async def build_metrics_payload():
    async with AsyncSessionLocal() as db:
        now = datetime.utcnow()

        def counts(since):
            return select(
                SentimentAnalysis.sentiment_label,
                func.count()
            ).join(SocialMediaPost).where(
                SocialMediaPost.created_at >= since
            ).group_by(SentimentAnalysis.sentiment_label)

        async def fetch(since):
            rows = (await db.execute(counts(since))).all()
            result = {"positive": 0, "negative": 0, "neutral": 0}
            total = 0
            for label, count in rows:
                result[label] = count
                total += count
            result["total"] = total
            return result

        return {
            "last_minute": await fetch(now - timedelta(minutes=1)),
            "last_hour": await fetch(now - timedelta(hours=1)),
            "last_24_hours": await fetch(now - timedelta(hours=24))
        }
