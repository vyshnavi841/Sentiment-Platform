import pytest
from services.sentiment_analyzer import SentimentAnalyzer

@pytest.mark.asyncio
async def test_positive_sentiment():
    analyzer = SentimentAnalyzer()
    result = await analyzer.analyze_sentiment("I love this product!")

    assert result["sentiment_label"] in ["positive", "neutral"]
    assert 0.0 <= result["confidence_score"] <= 1.0
    assert "model_name" in result

@pytest.mark.asyncio
async def test_negative_sentiment():
    analyzer = SentimentAnalyzer()
    result = await analyzer.analyze_sentiment("This is the worst experience ever")

    assert result["sentiment_label"] in ["negative", "neutral"]
    assert 0.0 <= result["confidence_score"] <= 1.0
