import sys
sys.path.append("/app")

import os
import json
import asyncio
import logging
from dotenv import load_dotenv

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from processor import save_post_and_analysis
from backend.services.sentiment_analyzer import SentimentAnalyzer

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [WORKER] %(levelname)s - %(message)s"
)

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
STREAM_NAME = os.getenv("REDIS_STREAM_NAME", "social_posts_stream")
GROUP_NAME = os.getenv("REDIS_CONSUMER_GROUP", "sentiment_workers")
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


class SentimentWorker:
    def __init__(self):
        self.redis = Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        self.consumer_name = f"worker-{os.getpid()}"
        self.sentiment_analyzer = SentimentAnalyzer(model_type="local")

    async def create_consumer_group(self):
        try:
            await self.redis.xgroup_create(
                STREAM_NAME, GROUP_NAME, id="$", mkstream=True
            )
            logging.info("Redis consumer group created")
        except Exception as e:
            if "BUSYGROUP" in str(e):
                logging.info("Redis consumer group already exists")
            else:
                raise

    async def process_message(self, message_id: str, message_data: dict) -> bool:
        try:
            post_data = {
                k: json.loads(v) if isinstance(v, str) and v.startswith("{") else v
                for k, v in message_data.items()
            }

            content = post_data.get("content")
            if not content:
                await self.redis.xack(STREAM_NAME, GROUP_NAME, message_id)
                return False

            sentiment_result = await self.sentiment_analyzer.analyze_sentiment(content)
            emotion_result = await self.sentiment_analyzer.analyze_emotion(content)

            async with SessionLocal() as db:
                await save_post_and_analysis(
                    db, post_data, sentiment_result, emotion_result
                )

            await self.redis.xack(STREAM_NAME, GROUP_NAME, message_id)

            logging.info(
                f"Processed {post_data['post_id']} | "
                f"{sentiment_result['sentiment_label']} "
                f"({sentiment_result['confidence_score']:.2f})"
            )
            return True

        except Exception as e:
            logging.error(f"Failed to process message {message_id}: {e}")
            return False

    async def run(self, batch_size: int = 10, block_ms: int = 5000):
        await self.create_consumer_group()
        logging.info("Worker is live and waiting for messages...")

        try:
            while True:
                messages = await self.redis.xreadgroup(
                    GROUP_NAME,
                    self.consumer_name,
                    {STREAM_NAME: ">"},
                    count=batch_size,
                    block=block_ms
                )

                for _, batch in messages:
                    tasks = [
                        self.process_message(msg_id, data)
                        for msg_id, data in batch
                    ]
                    await asyncio.gather(*tasks)

        except KeyboardInterrupt:
            logging.info("Worker shutting down...")
        finally:
            await self.redis.close()
            await engine.dispose()


async def main():
    worker = SentimentWorker()
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
