from celery import Celery
from .config import settings

celery = Celery("shiliu_parser", broker=settings.redis_url, backend=settings.redis_url, include=["app.tasks"])
celery.conf.update(
    task_serializer="json", result_serializer="json", accept_content=["json"],
    task_track_started=True, timezone="UTC", enable_utc=True,
    beat_schedule={"cleanup-expired-media": {"task": "app.tasks.cleanup_expired_media", "schedule": 3600.0}},
    task_routes={"app.tasks.parse_url": {"queue": "parsing"},
        "app.tasks.download_media": {"queue": "parsing"}}
)
