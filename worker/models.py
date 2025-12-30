from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class SocialMediaPost(Base):
    __tablename__ = "social_media_posts"

    post_id = Column(String, primary_key=True)
    source = Column(String)
    content = Column(String)
    author = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    analyses = relationship("SentimentAnalysis", back_populates="post")


class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analysis"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(String, ForeignKey("social_media_posts.post_id"))
    model_name = Column(String)
    sentiment_label = Column(String)
    confidence_score = Column(Float)
    emotion = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("SocialMediaPost", back_populates="analyses")
