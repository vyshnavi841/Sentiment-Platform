from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float,
    ForeignKey, Index, JSON
)
from sqlalchemy.sql import func
from .database import Base


class SocialMediaPost(Base):
    __tablename__ = "social_media_posts"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(String(255), unique=True, nullable=False, index=True)
    source = Column(String(50), nullable=False, index=True)
    content = Column(Text, nullable=False)
    author = Column(String(255))
    created_at = Column(DateTime, nullable=False, index=True)
    ingested_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("idx_social_posts_created_at", "created_at"),
    )


class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analysis"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(
        String(255),
        ForeignKey("social_media_posts.post_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    model_name = Column(String(100), nullable=False)
    sentiment_label = Column(String(20), nullable=False)
    confidence_score = Column(Float, nullable=False)
    emotion = Column(String(50))
    analyzed_at = Column(DateTime, server_default=func.now(), index=True)

    __table_args__ = (
        Index("idx_sentiment_post_id", "post_id"),
        Index("idx_sentiment_analyzed_at", "analyzed_at"),
    )


class SentimentAlert(Base):
    __tablename__ = "sentiment_alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(50), nullable=False)
    threshold_value = Column(Float, nullable=False)
    actual_value = Column(Float, nullable=False)
    window_start = Column(DateTime, nullable=False)
    window_end = Column(DateTime, nullable=False)
    post_count = Column(Integer, nullable=False)
    triggered_at = Column(DateTime, server_default=func.now(), index=True)
    details = Column(JSON, nullable=True)

    __table_args__ = (
        Index("idx_alerts_triggered_at", "triggered_at"),
    )
