from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta
from typing import Optional
import os
import json

from redis.asyncio import Redis
from dotenv import load_dotenv

from models.database import get_db
from models.models import SocialMediaPost, SentimentAnalysis

load_dotenv()
router = APIRouter()

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
CACHE_PREFIX = os.getenv("REDIS_CACHE_PREFIX", "sentiment_cache")

redis = None if REDIS_HOST == "disabled" else Redis(
    host=REDIS_HOST, port=REDIS_PORT, decode_responses=True
)

# =====================================================
# 1️⃣ Health Check
# =====================================================
@router.get("/api/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(select(1))
        db_status = "connected"
    except Exception:
        db_status = "disconnected"

    try:
        if redis:
            await redis.ping()
            redis_status = "connected"
        else:
            redis_status = "disabled"
    except Exception:
        redis_status = "disconnected"

    if db_status != "connected":
        status = "unhealthy"
    elif redis_status != "connected":
        status = "degraded"
    else:
        status = "healthy"

    now = datetime.utcnow()
    one_hour_ago = now - timedelta(hours=1)

    total_posts = await db.scalar(select(func.count()).select_from(SocialMediaPost))
    total_analyses = await db.scalar(select(func.count()).select_from(SentimentAnalysis))
    recent_posts = await db.scalar(
        select(func.count())
        .select_from(SocialMediaPost)
        .where(SocialMediaPost.created_at >= one_hour_ago)
    )

    if status == "unhealthy":
        raise HTTPException(status_code=503, detail="Service unavailable")

    return {
        "status": status,
        "timestamp": now.isoformat(),
        "services": {
            "database": db_status,
            "redis": redis_status
        },
        "stats": {
            "total_posts": total_posts or 0,
            "total_analyses": total_analyses or 0,
            "recent_posts_1h": recent_posts or 0
        }
    }

# =====================================================
# 2️⃣ Get Posts
# =====================================================
@router.get("/api/posts")
async def get_posts(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    source: Optional[str] = None,
    sentiment: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db)
):
    base_query = (
        select(SocialMediaPost, SentimentAnalysis)
        .join(SentimentAnalysis, SocialMediaPost.post_id == SentimentAnalysis.post_id)
    )

    if source:
        base_query = base_query.where(SocialMediaPost.source == source)
    if sentiment:
        base_query = base_query.where(SentimentAnalysis.sentiment_label == sentiment)
    if start_date:
        base_query = base_query.where(SocialMediaPost.created_at >= start_date)
    if end_date:
        base_query = base_query.where(SocialMediaPost.created_at <= end_date)

    total = await db.scalar(
        select(func.count()).select_from(base_query.subquery())
    )

    result = await db.execute(
        base_query
        .order_by(SocialMediaPost.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    posts = []
    for post, analysis in result.all():
        posts.append({
            "post_id": post.post_id,
            "source": post.source,
            "content": post.content,
            "author": post.author,
            "created_at": post.created_at.isoformat(),
            "sentiment": {
                "label": analysis.sentiment_label,
                "confidence": analysis.confidence_score,
                "emotion": analysis.emotion,
                "model_name": analysis.model_name
            }
        })

    return {
        "posts": posts,
        "total": total or 0,
        "limit": limit,
        "offset": offset
    }

# =====================================================
# 3️⃣ Sentiment Aggregate
# =====================================================
@router.get("/api/sentiment/aggregate")
async def sentiment_aggregate(
    period: str = Query(..., regex="^(minute|hour|day)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db)
):
    end_date = end_date or datetime.utcnow()
    start_date = start_date or (end_date - timedelta(hours=24))

    trunc = func.date_trunc(period, SocialMediaPost.created_at)

    result = await db.execute(
        select(
            trunc.label("timestamp"),
            SentimentAnalysis.sentiment_label,
            func.count().label("count"),
            func.avg(SentimentAnalysis.confidence_score).label("avg_conf")
        )
        .join(SentimentAnalysis, SocialMediaPost.post_id == SentimentAnalysis.post_id)
        .where(SocialMediaPost.created_at.between(start_date, end_date))
        .group_by("timestamp", SentimentAnalysis.sentiment_label)
        .order_by("timestamp")
    )

    buckets = {}
    for ts, label, count, avg_conf in result.all():
        key = ts.isoformat()
        buckets.setdefault(key, {
            "timestamp": key,
            "positive_count": 0,
            "negative_count": 0,
            "neutral_count": 0,
            "average_confidence": 0.0
        })
        buckets[key][f"{label}_count"] = count
        buckets[key]["average_confidence"] = round(avg_conf or 0, 4)

    return {
        "period": period,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "data": list(buckets.values())
    }

# =====================================================
# 4️⃣ Sentiment Distribution
# =====================================================
@router.get("/api/sentiment/distribution")
async def sentiment_distribution(
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    cache_key = f"{CACHE_PREFIX}:dist:{hours}"

    if redis:
        cached = await redis.get(cache_key)
        if cached:
            payload = json.loads(cached)
            payload["cached"] = True
            return payload

    since = datetime.utcnow() - timedelta(hours=hours)

    result = await db.execute(
        select(
            SentimentAnalysis.sentiment_label,
            func.count()
        )
        .join(SocialMediaPost, SocialMediaPost.post_id == SentimentAnalysis.post_id)
        .where(SocialMediaPost.created_at >= since)
        .group_by(SentimentAnalysis.sentiment_label)
    )

    counts = {"positive": 0, "negative": 0, "neutral": 0}
    total = 0
    for label, count in result.all():
        counts[label] = count
        total += count

    percentages = {
        k: round((v / total) * 100, 2) if total else 0.0
        for k, v in counts.items()
    }

    response = {
        "timeframe_hours": hours,
        "distribution": counts,
        "total": total,
        "percentages": percentages,
        "cached": False,
        "cached_at": datetime.utcnow().isoformat()
    }

    if redis:
        await redis.setex(cache_key, 60, json.dumps(response))

    return response
