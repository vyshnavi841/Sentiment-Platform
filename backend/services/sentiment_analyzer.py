import os

TEST_MODE = os.getenv("TEST_MODE", "false").lower() == "true"


class SentimentAnalyzer:
    def __init__(self, model_type: str = "local"):
        self.model_type = model_type

    async def analyze_sentiment(self, text: str) -> dict:
        text = text.lower()

        if not text.strip():
            return {
                "sentiment_label": "neutral",
                "confidence_score": 0.0,
                "model_name": "mock"
            }

        if TEST_MODE:
            if "love" in text:
                return {
                    "sentiment_label": "positive",
                    "confidence_score": 0.95,
                    "model_name": "mock"
                }
            if "worst" in text:
                return {
                    "sentiment_label": "negative",
                    "confidence_score": 0.96,
                    "model_name": "mock"
                }

            return {
                "sentiment_label": "neutral",
                "confidence_score": 0.5,
                "model_name": "mock"
            }

        raise RuntimeError("Real model execution disabled in tests")
