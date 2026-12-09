from contextlib import asynccontextmanager
from pathlib import Path
from .hardening import router as security_router, send_verification
import pyotp, base64, hashlib, jwt
from cryptography.fernet import Fernet
from uuid import UUID
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, func, desc
from .config import settings
from .db import get_db, SessionLocal
from .models import ParseTask, User, AuditLog
from .schemas import (
    ParseRequest, BulkParseRequest, TaskResponse, DownloadRequest,
    RegisterRequest, LoginRequest, UserResponse, AdminUserUpdate,
)
from .security import validate_public_url
from .tasks import parse_url, download_media
from .auth import (
    COOKIE_NAME, create_access_token, get_current_user, require_admin,
    hash_password, verify_password,
)
from .limits import enforce_rate_limit

@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.app_env.lower() == "production":
        if len(settings.jwt_secret) < 40 or settings.jwt_secret == "development-only-change-me-before-deploy":
            raise RuntimeError("生产环境必须设置至少 40 位随机 JWT_SECRET")
        if not settings.cookie_secure:
            raise RuntimeError("生产环境必须启用 COOKIE_SECURE=true（HTTPS）")
    # Admin is provisioned only when explicit credentials are supplied via environment.
    if bool(settings.admin_email) != bool(settings.admin_password):
        raise RuntimeError("ADMIN_EMAIL 和 ADMIN_PASSWORD 必须同时配置")
    if settings.app_env.lower() == "production" and (not settings.smtp_host or not settings.smtp_from or not settings.smtp_starttls):
        raise RuntimeError("生产环境必须配置 SMTP_HOST、SMTP_FROM 并启用 STARTTLS")
    if settings.app_env.lower() == "production" and not settings.egress_proxy:
        raise RuntimeError("生产环境必须配置受控 EGRESS_PROXY")
    if settings.admin_email and settings.admin_password:
        if len(settings.admin_password) < 12:
            raise RuntimeError("ADMIN_PASSWORD 至少需要 12 个字符")
        with SessionLocal() as db:
            email = settings.admin_email.strip().lower()
            existing = db.scalar(select(User).where(User.email == email))
            if not existing:
                db.add(User(email=email, password_hash=hash_password(settings.admin_password), role="admin"))
                db.commit()
            elif existing.role != "admin":
                raise RuntimeError("ADMIN_EMAIL 已被普通用户占用；请在数据库中审慎调整管理员角色")
    yield

app = FastAPI(title="Shiliu Media API", version="0.5.0", lifespan=lifespan)
app.include_router(security_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()],
    allow_credentials=True, allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.middleware("http")
async def csrf_origin_guard(request: Request, call_next):
    # SameSite cookies are the primary CSRF barrier; enforce Origin on cookie-auth writes too.
    if request.method in {"POST", "PATCH", "PUT", "DELETE"} and request.cookies.get(COOKIE_NAME):
        origin = request.headers.get("origin")
        allowed = {x.strip().rstrip("/") for x in settings.cors_origins.split(",") if x.strip()}
        if not origin or origin.rstrip("/") not in allowed:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "请求来源校验失败"}, status_code=403)
    return await call_next(request)

@app.middleware("http")
async def audit_http_mutations(request: Request, call_next):
    response = await call_next(request)
    if request.method in {"POST", "PATCH", "PUT", "DELETE"} or request.url.path == "/api/v1/auth/verify-email":
        actor_id = None
        token = request.cookies.get(COOKIE_NAME)
        auth_header = request.headers.get("authorization", "")
        if auth_header.lower().startswith("bearer "):
            token = auth_header[7:].strip()
        if token:
            try:
                claims = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm],
                                    issuer="shiliu-api", audience="shiliu-web")
                actor_id = UUID(claims["sub"])
            except Exception:
                actor_id = None
        try:
            with SessionLocal() as audit_db:
                audit_db.add(AuditLog(actor_user_id=actor_id, action="http.request",
                                      target=request.method + " " + request.url.path,
                                      ip_address=client_identity(request)))
                audit_db.commit()
        except Exception:
            # Do not turn a completed application response into a 500 due to a secondary audit write.
            pass
    return response

def audit(db: Session, action: str, request: Request, user: User | None = None, target: str | None = None):
    db.add(AuditLog(actor_user_id=user.id if user else None, action=action, target=target, ip_address=client_identity(request)))
    db.commit()

def client_identity(request: Request) -> str:
    # Do not trust arbitrary X-Forwarded-For values unless the reverse proxy is configured to overwrite them.
    return request.client.host if request.client else "unknown"

def create_task(url: str, user: User, db: Session):
    try:
        validate_public_url(url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    row = ParseTask(source_url=url, status="queued", user_id=user.id)
    db.add(row)
    db.commit()
    db.refresh(row)
    parse_url.delay(str(row.id))
    return row

def owned_task(task_id: UUID, user: User, db: Session) -> ParseTask:
    row = db.scalar(select(ParseTask).where(ParseTask.id == task_id, ParseTask.user_id == user.id))
    if not row:
        # Avoid leaking whether another user's task ID exists.
        raise HTTPException(status_code=404, detail="任务不存在")
    return row

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/v1/auth/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    if not settings.registration_enabled:
        raise HTTPException(status_code=403, detail="暂未开放注册")
    enforce_rate_limit("register", client_identity(request), 5, 3600)
    email = str(payload.email).strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="该邮箱已注册")
    user = User(email=email, password_hash=hash_password(payload.password), role="user", storage_quota_bytes=settings.storage_quota_bytes)
    db.add(user)
    db.commit()
    db.refresh(user)
    audit(db, 'auth.register', request, user, str(user.id))
    try:
        send_verification(user)
    except Exception:
        db.delete(user)
        db.commit()
        raise HTTPException(status_code=503, detail='验证邮件发送失败，请检查邮件服务配置')
    return user

@app.post("/api/v1/auth/login", response_model=UserResponse)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    enforce_rate_limit("login-ip", client_identity(request), 10, 900)
    email = str(payload.email).strip().lower()
    enforce_rate_limit("login-account", email, 8, 900)
    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(payload.password, user.password_hash) or not user.is_active:
        audit(db, "auth.login_failed", request, target=email)
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    if user.mfa_enabled:
        if not payload.totp_code or not user.mfa_secret_encrypted:
            raise HTTPException(status_code=401, detail='需要多重身份验证码')
        key = base64.urlsafe_b64encode(hashlib.sha256(settings.jwt_secret.encode()).digest())
        secret = Fernet(key).decrypt(user.mfa_secret_encrypted.encode()).decode()
        if not pyotp.TOTP(secret).verify(payload.totp_code, valid_window=1):
            raise HTTPException(status_code=401, detail='多重身份验证码错误')
    token = create_access_token(user)
    response.set_cookie(
        key=COOKIE_NAME, value=token, httponly=True, secure=settings.cookie_secure,
        samesite="lax", max_age=settings.access_token_minutes * 60,
        path="/",
    )
    audit(db, 'auth.login', request, user, str(user.id))
    return user

@app.post("/api/v1/auth/logout")
def logout(request: Request, response: Response, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.token_version += 1
    db.commit()
    audit(db, 'auth.logout', request, user, str(user.id))
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, secure=settings.cookie_secure, samesite="lax")
    return {"ok": True}

@app.get("/api/v1/auth/me", response_model=UserResponse)
def auth_me(user: User = Depends(get_current_user)):
    return user

@app.post("/api/v1/parse", response_model=TaskResponse, status_code=202)
def parse_one(payload: ParseRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit("parse", str(user.id), 30, 60)
    if settings.app_env.lower() == "production" and not user.email_verified:
        raise HTTPException(status_code=403, detail="请先完成邮箱验证")
    audit(db, "parse.create", request, user)
    return create_task(str(payload.url), user, db)

@app.post("/api/v1/parse/bulk", response_model=list[TaskResponse], status_code=202)
def parse_bulk(payload: BulkParseRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit("parse", str(user.id), 10, 60)
    if settings.app_env.lower() == "production" and not user.email_verified:
        raise HTTPException(status_code=403, detail="请先完成邮箱验证")
    audit(db, "parse.bulk_create", request, user)
    if len(payload.urls) > settings.max_bulk_urls:
        raise HTTPException(status_code=400, detail=f"单次最多 {settings.max_bulk_urls} 条链接")
    return [create_task(str(url), user, db) for url in payload.urls]

@app.get("/api/v1/tasks", response_model=list[TaskResponse])
def list_my_tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db), limit: int = 50):
    limit = max(1, min(limit, 100))
    return list(db.scalars(select(ParseTask).where(ParseTask.user_id == user.id).order_by(desc(ParseTask.created_at)).limit(limit)))

@app.get("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return owned_task(task_id, user, db)

@app.post("/api/v1/tasks/{task_id}/download", response_model=TaskResponse, status_code=202)
def request_download(task_id: UUID, payload: DownloadRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = owned_task(task_id, user, db)
    if row.status != "succeeded":
        raise HTTPException(status_code=409, detail="请先等待解析成功")
    if row.download_status in {"queued", "processing", "succeeded"}:
        return row
    used = sum(p.stat().st_size for p in Path("/data/media").glob(str(user.id) + "/**/*") if p.is_file())
    if used >= user.storage_quota_bytes:
        raise HTTPException(status_code=413, detail="存储空间配额已用完")
    audit(db, "download.request", request, user, str(task_id))
    row.download_status = "queued"
    row.download_error = None
    db.commit()
    db.refresh(row)
    download_media.delay(str(row.id), payload.max_height, payload.audio_only)
    return row

@app.get("/api/v1/tasks/{task_id}/file")
def get_download_file(task_id: UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = owned_task(task_id, user, db)
    if row.download_status != "succeeded" or not row.file_path:
        raise HTTPException(status_code=409, detail="文件尚未准备完成")
    base = Path("/data/media").resolve()
    target = Path(row.file_path).resolve()
    if base not in target.parents or not target.is_file():
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(target, filename=row.file_name or target.name, media_type="application/octet-stream")

# Administrator API
@app.get("/api/v1/admin/overview")
def admin_overview(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return {
        "users": db.scalar(select(func.count()).select_from(User)) or 0,
        "active_users": db.scalar(select(func.count()).select_from(User).where(User.is_active.is_(True))) or 0,
        "tasks": db.scalar(select(func.count()).select_from(ParseTask)) or 0,
        "queued_tasks": db.scalar(select(func.count()).select_from(ParseTask).where(ParseTask.status == "queued")) or 0,
        "failed_tasks": db.scalar(select(func.count()).select_from(ParseTask).where(ParseTask.status == "failed")) or 0,
    }

@app.get("/api/v1/admin/users", response_model=list[UserResponse])
def admin_users(admin: User = Depends(require_admin), db: Session = Depends(get_db), limit: int = 100):
    limit = max(1, min(limit, 200))
    return list(db.scalars(select(User).order_by(desc(User.created_at)).limit(limit)))

@app.patch("/api/v1/admin/users/{user_id}", response_model=UserResponse)
def admin_update_user(user_id: UUID, payload: AdminUserUpdate, request: Request, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")
    if target.id == admin.id and (not payload.is_active or payload.role == "user"):
        raise HTTPException(status_code=400, detail="不能停用或降级当前管理员账号")
    target.is_active = payload.is_active
    if payload.role:
        target.role = payload.role
    db.commit()
    db.refresh(target)
    audit(db, 'admin.user.update', request, admin, str(target.id))
    return target

@app.get("/api/v1/admin/tasks", response_model=list[TaskResponse])
def admin_tasks(admin: User = Depends(require_admin), db: Session = Depends(get_db), limit: int = 100):
    limit = max(1, min(limit, 200))
    return list(db.scalars(select(ParseTask).order_by(desc(ParseTask.created_at)).limit(limit)))


@app.post('/api/v1/auth/sessions/revoke-all')
def revoke_all_sessions(request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.token_version += 1
    db.commit()
    audit(db, 'auth.sessions.revoke_all', request, user, str(user.id))
    return {'ok': True, 'message': '所有会话已撤销，请重新登录'}

@app.get('/api/v1/admin/audit')
def admin_audit(admin: User = Depends(require_admin), db: Session = Depends(get_db), limit: int = 100):
    limit = max(1, min(limit, 500))
    rows = db.scalars(select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit))
    return [{'id': x.id, 'actor_user_id': str(x.actor_user_id) if x.actor_user_id else None, 'action': x.action, 'target': x.target, 'ip_address': x.ip_address, 'created_at': x.created_at} for x in rows]
