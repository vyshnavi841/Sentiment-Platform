import os
import asyncio
import json
import random
import logging
from datetime import datetime, timezone

from redis.asyncio import Redis
from faker import Faker
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [INGESTER] %(levelname)s - %(message)s"
)

fake = Faker()

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
STREAM_NAME = os.getenv("REDIS_STREAM_NAME", "social_posts_stream")
POSTS_PER_MINUTE = int(os.getenv("POSTS_PER_MINUTE", 60))


class DataIngester:
    """
    Publishes simulated social media posts to Redis Stream
    """

    def __init__(self, redis_client: Redis, stream_name: str, posts_per_minute: int = 60):
        self.redis = redis_client
        self.stream_name = stream_name
        self.delay = 60 / posts_per_minute

        self.positive_templates = [
            "I absolutely love {product}! It's amazing.",
            "{product} exceeded my expectations!",
            "So happy with {product}, great experience!"
        ]

        self.negative_templates = [
            "Very disappointed with {product}.",
            "Terrible experience using {product}.",
            "I hate {product}, not recommended."
        ]

        self.neutral_templates = [
            "Just tried {product}.",
            "Received {product} today.",
            "Using {product} for the first time."
        ]

        self.products = [
            "iPhone 16",
            "Tesla Model 3",
            "ChatGPT",
            "Netflix",
            "Amazon Prime",
            "Google Pixel"
        ]

        self.sources = ["reddit", "twitter", "facebook"]

    def generate_post(self) -> dict:
        sentiment_type = random.choices(
            ["positive", "neutral", "negative"],
            weights=[40, 30, 30],
            k=1
        )[0]

        product = random.choice(self.products)

        if sentiment_type == "positive":
            content = random.choice(self.positive_templates).format(product=product)
        elif sentiment_type == "negative":
            content = random.choice(self.negative_templates).format(product=product)
        else:
            content = random.choice(self.neutral_templates).format(product=product)

        return {
            "post_id": f"post_{fake.uuid4()}",
            "source": random.choice(self.sources),
            "content": content,
            "author": fake.user_name(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }

    async def publish_post(self, post_data: dict) -> bool:
        try:
            fields = {
                k: v if isinstance(v, str) else json.dumps(v)
                for k, v in post_data.items()
            }
            await self.redis.xadd(self.stream_name, fields)
            logging.info(f"Published post_id={post_data['post_id']}")
            return True
        except Exception as e:
            logging.error(f"Failed to publish post: {e}")
            return False

    async def start(self, duration_seconds: int | None = None):
        logging.info("Ingester started...")
        start_time = asyncio.get_event_loop().time()

        try:
            while True:
                if duration_seconds and (asyncio.get_event_loop().time() - start_time) > duration_seconds:
                    break

                post = self.generate_post()
                await self.publish_post(post)
                await asyncio.sleep(self.delay)
        except KeyboardInterrupt:
            logging.info("Ingester stopped manually.")
        finally:
            await self.redis.close()
            logging.info("Redis connection closed.")


async def main():
    redis = Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    ingester = DataIngester(redis, STREAM_NAME, POSTS_PER_MINUTE)
    await ingester.start()


if __name__ == "__main__":
    asyncio.run(main())
