from celery import Celery
from app.config import REDIS_URL
import logging

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "deribit_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=['tasks.price_fetcher']  # Include task modules
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=60,   # 60 seconds soft limit
    worker_prefetch_multiplier=1,  # Prefetch one task at a time
    task_acks_late=True,  # Acknowledge tasks after completion
    result_expires=3600,  # Results expire after 1 hour
    broker_connection_retry_on_startup=True,  # Retry connection on startup
)

# Schedule tasks
celery_app.conf.beat_schedule = {
    'fetch-prices-every-minute': {
        'task': 'tasks.price_fetcher.fetch_prices',
        'schedule': 60.0,  # Every minute
        'options': {'expires': 50.0}  # Task expires after 50 seconds
    },
}

logger.info("✅ Celery app configured with beat schedule: every minute")