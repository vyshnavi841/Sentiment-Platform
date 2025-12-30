import json
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from transformers import pipeline
from redis.asyncio import Redis

from models import SocialMediaPost, SentimentAnalysis

# ----------------------------
# Load HuggingFace Model ONCE
# ----------------------------
sentiment_model = pipeline("sentiment-analysis")

# Redis for live streaming
redis = Redis(host="redis", port=6379, decode_responses=True)

# ----------------------------
# AI Inference
# ----------------------------
def process_sentiment(text: str):
    result = sentiment_model(text)[0]

    return {
        "model_name": "distilbert-base-uncased-finetuned-sst-2-english",
        "sentiment_label": result["label"],
        "confidence_score": float(result["score"])
    }

# ----------------------------
# Save to PostgreSQL + Publish to Redis
# ----------------------------
async def save_post_and_analysis(
    db: AsyncSession,
    post_data: dict,
    sentiment_result: dict,
    emotion_result: dict
):
    result = await db.execute(
        select(SocialMediaPost).where(
            SocialMediaPost.post_id == post_data["post_id"]
        )
    )
    post = result.scalar_one_or_none()

    if not post:
        post = SocialMediaPost(
            post_id=post_data["post_id"],
            source=post_data["source"],
            content=post_data["content"],
            author=post_data["author"],
            created_at=datetime.fromisoformat(post_data["created_at"]).replace(tzinfo=None)
        )
        db.add(post)

    analysis = SentimentAnalysis(
        post_id=post_data["post_id"],
        model_name=sentiment_result["model_name"],
        sentiment_label=sentiment_result["sentiment_label"],
        confidence_score=sentiment_result["confidence_score"],
        emotion=emotion_result["emotion"]
    )

    db.add(analysis)
    await db.commit()

    #  Publish to Redis for FastAPI → WebSocket
    await redis.publish(
        "sentiment_stream",
        json.dumps({
            "post_id": post_data["post_id"],
            "content": post_data["content"],
            "sentiment": sentiment_result["sentiment_label"],
            "confidence": sentiment_result["confidence_score"],
            "created_at": post_data["created_at"]
        })
    )
