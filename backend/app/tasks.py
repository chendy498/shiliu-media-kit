from datetime import datetime, timezone
from pathlib import Path
import shutil
from .celery_app import celery
from .db import SessionLocal
from .models import ParseTask, User
from .config import settings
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
        owner_id = str(row.user_id) if row.user_id else "orphan"
        owner = db.get(User, row.user_id) if row.user_id else None
        if not owner:
            _update(task_id, download_status="failed", download_error="任务所有者不存在")
            return
        used = sum(p.stat().st_size for p in MEDIA_ROOT.glob(str(owner.id) + "/**/*") if p.is_file())
        remaining = max(0, owner.storage_quota_bytes - used)
        if remaining <= 0:
            _update(task_id, download_status="failed", download_error="存储空间配额已用完")
            return
    task_dir = (MEDIA_ROOT / owner_id / task_id).resolve()
    if MEDIA_ROOT not in task_dir.parents:
        _update(task_id, download_status="failed", download_error="非法存储路径")
        return
    _update(task_id, download_status="processing", download_error=None)
    try:
        engine = engine_for_url(source_url)
        output = engine.download(source_url, task_dir, max_height=max_height, audio_only=audio_only, max_filesize=remaining)
        with SessionLocal() as db:
            row = db.get(ParseTask, task_id)
            owner = db.get(User, row.user_id) if row and row.user_id else None
            used = sum(p.stat().st_size for p in MEDIA_ROOT.glob(str(owner.id) + "/**/*") if p.is_file()) if owner else 0
            if not owner or used > owner.storage_quota_bytes:
                output.unlink(missing_ok=True)
                raise RuntimeError("下载完成后超出账户存储配额，文件已删除")
        _update(task_id, download_status="succeeded", file_path=str(output), file_name=output.name,
                download_error=None)
    except Exception as exc:
        _update(task_id, download_status="failed", download_error=str(exc)[:400])


@celery.task(name="app.tasks.cleanup_expired_media")
def cleanup_expired_media():
    from datetime import timedelta
    from sqlalchemy import select
    cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.task_ttl_hours)
    removed = 0
    with SessionLocal() as db:
        rows = list(db.scalars(select(ParseTask).where(ParseTask.created_at < cutoff)))
        for row in rows:
            task_dir = (MEDIA_ROOT / str(row.user_id) / str(row.id)).resolve()
            if MEDIA_ROOT in task_dir.parents and task_dir.is_dir():
                shutil.rmtree(task_dir, ignore_errors=True)
                removed += 1
            elif row.file_path:
                path = Path(row.file_path).resolve()
                if MEDIA_ROOT in path.parents and path.is_file():
                    path.unlink(missing_ok=True)
                    removed += 1
            db.delete(row)
        db.commit()
    return {"expired_tasks": len(rows), "removed_files": removed}
