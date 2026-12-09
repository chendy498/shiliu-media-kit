from datetime import datetime, timezone
from pathlib import Path
from .celery_app import celery
from .db import SessionLocal
from .models import ParseTask
from .engines.registry import engine_for_url

MEDIA_ROOT = Path("/data/media").resolve()

def _update(task_id, **fields):
    with SessionLocal() as db:
        row = db.get(ParseTask, task_id)
        if row:
            for key, value in fields.items():
                setattr(row, key, value)
            row.updated_at = datetime.now(timezone.utc)
            db.commit()

@celery.task(name="app.tasks.parse_url", bind=True, max_retries=1)
def parse_url(self, task_id: str):
    with SessionLocal() as db:
        row = db.get(ParseTask, task_id)
        if not row:
            return
        url = row.source_url
    _update(task_id, status="processing", error=None)
    try:
        host_engine = engine_for_url(url)
        result = host_engine.extract(url)
        _update(task_id, status="succeeded", platform=result.get("extractor"),
                result=result, error=None)
    except Exception as exc:
        _update(task_id, status="failed", error=str(exc)[:500])

@celery.task(name="app.tasks.download_media", bind=True, max_retries=0)
def download_media(self, task_id: str, max_height: int | None = None, audio_only: bool = False):
    task_dir = (MEDIA_ROOT / task_id).resolve()
    if MEDIA_ROOT not in task_dir.parents:
        _update(task_id, download_status="failed", download_error="非法存储路径")
        return
    with SessionLocal() as db:
        row = db.get(ParseTask, task_id)
        if not row:
            return
        source_url = row.source_url
    _update(task_id, download_status="processing", download_error=None)
    try:
        engine = engine_for_url(source_url)
        output = engine.download(source_url, task_dir, max_height=max_height, audio_only=audio_only)
        _update(task_id, download_status="succeeded", file_path=str(output), file_name=output.name,
                download_error=None)
    except Exception as exc:
        _update(task_id, download_status="failed", download_error=str(exc)[:400])
