import pytest
import services.sentiment_analyzer as sa
from services.sentiment_analyzer import SentimentAnalyzer

@pytest.mark.asyncio
async def test_positive_sentiment(monkeypatch):
    monkeypatch.setattr(sa, "TEST_MODE", True)

    analyzer = SentimentAnalyzer()
    result = await analyzer.analyze_sentiment("I love this product")

    assert result["sentiment_label"] == "positive"


@pytest.mark.asyncio
async def test_negative_sentiment(monkeypatch):
    monkeypatch.setattr(sa, "TEST_MODE", True)

    analyzer = SentimentAnalyzer()
    result = await analyzer.analyze_sentiment("This is the worst experience")

    assert result["sentiment_label"] == "negative"
