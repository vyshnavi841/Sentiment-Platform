import os
import asyncio
import json
from typing import List
from tenacity import retry, stop_after_attempt, wait_exponential
import httpx

from transformers import pipeline

# -----------------------------
# Environment Variables
# -----------------------------
HF_SENTIMENT_MODEL = os.getenv(
    "HUGGINGFACE_MODEL",
    "distilbert-base-uncased-finetuned-sst-2-english"
)
HF_EMOTION_MODEL = os.getenv(
    "EMOTION_MODEL",
    "j-hartmann/emotion-english-distilroberta-base"
)

EXTERNAL_LLM_PROVIDER = os.getenv("EXTERNAL_LLM_PROVIDER", "groq")
EXTERNAL_LLM_API_KEY = os.getenv("EXTERNAL_LLM_API_KEY")
EXTERNAL_LLM_MODEL = os.getenv("EXTERNAL_LLM_MODEL")

# -----------------------------
# Hugging Face Pipelines (cached)
# -----------------------------
_sentiment_pipeline = pipeline(
    "text-classification",
    model=HF_SENTIMENT_MODEL,
    return_all_scores=True,
    device=-1
)

_emotion_pipeline = pipeline(
    "text-classification",
    model=HF_EMOTION_MODEL,
    return_all_scores=True,
    device=-1
)


class SentimentAnalyzer:
    """
    Unified interface for sentiment and emotion analysis
    """

    def __init__(self, model_type: str = "local"):
        self.model_type = model_type

    # -----------------------------
    # Sentiment Analysis
    # -----------------------------
    async def analyze_sentiment(self, text: str) -> dict:
        if not text or not text.strip():
            return {
                "sentiment_label": "neutral",
                "confidence_score": 0.0,
                "model_name": HF_SENTIMENT_MODEL
            }

        if self.model_type == "local":
            return await self._local_sentiment(text)

        return await self._external_sentiment(text)

    async def _local_sentiment(self, text: str) -> dict:
        result = _sentiment_pipeline(text[:512])[0]

        scores = {r["label"].lower(): r["score"] for r in result}
        positive = scores.get("positive", 0.0)
        negative = scores.get("negative", 0.0)

        if abs(positive - negative) < 0.1:
            label = "neutral"
            confidence = max(positive, negative)
        elif positive > negative:
            label = "positive"
            confidence = positive
        else:
            label = "negative"
            confidence = negative

        return {
            "sentiment_label": label,
            "confidence_score": round(float(confidence), 4),
            "model_name": HF_SENTIMENT_MODEL
        }

    # -----------------------------
    # Emotion Detection
    # -----------------------------
    async def analyze_emotion(self, text: str) -> dict:
        if not text or len(text.strip()) < 10:
            return {
                "emotion": "neutral",
                "confidence_score": 0.0,
                "model_name": HF_EMOTION_MODEL
            }

        result = _emotion_pipeline(text[:512])[0]
        top = max(result, key=lambda x: x["score"])

        return {
            "emotion": top["label"].lower(),
            "confidence_score": round(float(top["score"]), 4),
            "model_name": HF_EMOTION_MODEL
        }

    # -----------------------------
    # External LLM (Fallback)
    # -----------------------------
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def _external_sentiment(self, text: str) -> dict:
        if not EXTERNAL_LLM_API_KEY:
            raise RuntimeError("External LLM API key not configured")

        prompt = f"""
Classify the sentiment of the following text.
Return ONLY valid JSON.

Text:
{text}

JSON format:
{{
  "sentiment_label": "positive | negative | neutral",
  "confidence_score": number between 0 and 1
}}
"""

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {EXTERNAL_LLM_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": EXTERNAL_LLM_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0
                }
            )

            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"].strip()

        parsed = json.loads(content)

        return {
            "sentiment_label": parsed["sentiment_label"].lower(),
            "confidence_score": float(parsed["confidence_score"]),
            "model_name": EXTERNAL_LLM_MODEL
        }

    # -----------------------------
    # Batch Processing
    # -----------------------------
    async def batch_analyze(self, texts: List[str]) -> List[dict]:
        if not texts:
            return []

        if self.model_type == "local":
            results = _sentiment_pipeline(
                [t[:512] for t in texts],
                batch_size=8
            )

            outputs = []
            for result in results:
                scores = {r["label"].lower(): r["score"] for r in result}
                positive = scores.get("positive", 0.0)
                negative = scores.get("negative", 0.0)

                if abs(positive - negative) < 0.1:
                    label = "neutral"
                    confidence = max(positive, negative)
                elif positive > negative:
                    label = "positive"
                    confidence = positive
                else:
                    label = "negative"
                    confidence = negative

                outputs.append({
                    "sentiment_label": label,
                    "confidence_score": round(float(confidence), 4),
                    "model_name": HF_SENTIMENT_MODEL
                })

            return outputs

        tasks = [self.analyze_sentiment(t) for t in texts]
        return await asyncio.gather(*tasks)
