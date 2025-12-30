import os
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from models.database import AsyncSessionLocal
from models.models import SocialMediaPost, SentimentAnalysis, SentimentAlert

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [ALERT] %(levelname)s - %(message)s"
)

# -----------------------------
# Environment Configuration
# -----------------------------
NEG_RATIO_THRESHOLD = float(os.getenv("ALERT_NEGATIVE_RATIO_THRESHOLD", 2.0))
WINDOW_MINUTES = int(os.getenv("ALERT_WINDOW_MINUTES", 5))
MIN_POSTS = int(os.getenv("ALERT_MIN_POSTS", 10))


class AlertService:
    """
    Monitors sentiment metrics and triggers alerts
    """

    async def check_thresholds(self, db: AsyncSession) -> Optional[dict]:
        now = datetime.utcnow()
        window_start = now - timedelta(minutes=WINDOW_MINUTES)

        result = await db.execute(
            select(
                func.lower(SentimentAnalysis.sentiment_label),
                func.count()
            )
            .join(SocialMediaPost, SocialMediaPost.post_id == SentimentAnalysis.post_id)
            .where(SocialMediaPost.created_at >= window_start)
            .group_by(func.lower(SentimentAnalysis.sentiment_label))
        )

        counts = {"positive": 0, "negative": 0, "neutral": 0}
        total = 0

        for label, count in result.all():
            if label in counts:
                counts[label] = count
                total += count

        if total < MIN_POSTS or counts["positive"] == 0:
            return None

        ratio = counts["negative"] / counts["positive"]

        if ratio <= NEG_RATIO_THRESHOLD:
            return None

        return {
            "alert_triggered": True,
            "alert_type": "high_negative_ratio",
            "threshold": NEG_RATIO_THRESHOLD,
            "actual_ratio": round(ratio, 2),
            "window_minutes": WINDOW_MINUTES,
            "metrics": {
                "positive_count": counts["positive"],
                "negative_count": counts["negative"],
                "neutral_count": counts["neutral"],
                "total_count": total
            },
            "window_start": window_start,
            "window_end": now,
            "timestamp": now.isoformat()
        }

    async def save_alert(self, db: AsyncSession, alert_data: dict) -> int:
        # Deduplicate alerts for the same window
        existing = await db.scalar(
            select(func.count())
            .select_from(SentimentAlert)
            .where(
                and_(
                    SentimentAlert.alert_type == alert_data["alert_type"],
                    SentimentAlert.window_start == alert_data["window_start"],
                    SentimentAlert.window_end == alert_data["window_end"]
                )
            )
        )

        if existing:
            return -1

        alert = SentimentAlert(
            alert_type=alert_data["alert_type"],
            threshold_value=alert_data["threshold"],
            actual_value=alert_data["actual_ratio"],
            window_start=alert_data["window_start"],
            window_end=alert_data["window_end"],
            post_count=alert_data["metrics"]["total_count"],
            details=alert_data["metrics"]
        )

        db.add(alert)
        await db.commit()
        return alert.id

    async def run_monitoring_loop(self, check_interval_seconds: int = 60):
        logging.info("Alert monitoring service started")

        while True:
            try:
                async with AsyncSessionLocal() as db:
                    alert_data = await self.check_thresholds(db)

                    if alert_data:
                        alert_id = await self.save_alert(db, alert_data)

                        if alert_id != -1:
                            logging.warning(
                                f"🚨 ALERT TRIGGERED | ID={alert_id} | "
                                f"ratio={alert_data['actual_ratio']}"
                            )

            except Exception as e:
                logging.error(f"Alert monitoring error: {e}")

            await asyncio.sleep(check_interval_seconds)
