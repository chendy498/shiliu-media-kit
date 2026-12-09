from datetime import datetime, timedelta, timezone
from uuid import UUID
from email.message import EmailMessage
import base64
import hashlib
import smtplib

import jwt
import pyotp
from cryptography.fernet import Fernet
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .auth import get_current_user
from .config import settings
from .db import get_db
from .models import User
from .limits import enforce_rate_limit

router = APIRouter(prefix="/api/v1/auth", tags=["security"])

def _cipher():
    key = base64.urlsafe_b64encode(hashlib.sha256(settings.jwt_secret.encode()).digest())
    return Fernet(key)

def send_verification(user: User):
    token = jwt.encode(
        {"sub": str(user.id), "purpose": "email-verification",
         "exp": datetime.now(timezone.utc) + timedelta(minutes=30)},
        settings.jwt_secret, algorithm=settings.jwt_algorithm,
    )
    if not settings.smtp_host or not settings.smtp_from:
        if settings.app_env.lower() == "production":
            raise RuntimeError("Production requires SMTP_HOST and SMTP_FROM")
        return
    message = EmailMessage()
    message["Subject"] = "Verify your Shiliu account"
    message["From"] = settings.smtp_from
    message["To"] = user.email
    message.set_content(settings.public_base_url.rstrip("/") +
                        "/api/v1/auth/verify-email?token=" + token)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        if settings.smtp_starttls:
            server.starttls()
        if settings.smtp_user:
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(message)

@router.get("/verify-email")
def verify_email(token: str, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        if payload.get("purpose") != "email-verification":
            raise ValueError("invalid purpose")
        user = db.get(User, UUID(payload["sub"]))
    except Exception:
        raise HTTPException(status_code=400, detail="Verification link is invalid or expired")
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.email_verified = True
    db.commit()
    return {"ok": True}

@router.post("/verification/resend")
def resend_verification(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit("verification-resend", str(user.id), 3, 3600)
    if user.email_verified:
        return {"ok": True, "message": "Email already verified"}
    try:
        send_verification(user)
    except Exception:
        raise HTTPException(status_code=503, detail="Unable to send verification email")
    return {"ok": True}

@router.post("/mfa/setup")
def mfa_setup(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    secret = pyotp.random_base32()
    user.mfa_secret_encrypted = _cipher().encrypt(secret.encode()).decode()
    user.mfa_enabled = False
    db.commit()
    return {"secret": secret, "provisioning_uri": pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="Shiliu")}

@router.post("/mfa/enable")
def mfa_enable(payload: dict, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit("mfa-enable", str(user.id), 5, 900)
    if not user.mfa_secret_encrypted:
        raise HTTPException(status_code=409, detail="Create an MFA secret first")
    secret = _cipher().decrypt(user.mfa_secret_encrypted.encode()).decode()
    if not pyotp.TOTP(secret).verify(str(payload.get("code", "")), valid_window=1):
        raise HTTPException(status_code=400, detail="Invalid authenticator code")
    user.mfa_enabled = True
    user.token_version += 1
    db.commit()
    return {"ok": True, "mfa_enabled": True}

@router.post("/mfa/disable")
def mfa_disable(payload: dict, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit("mfa-disable", str(user.id), 5, 900)
    if not user.mfa_enabled or not user.mfa_secret_encrypted:
        raise HTTPException(status_code=409, detail="MFA is not enabled")
    secret = _cipher().decrypt(user.mfa_secret_encrypted.encode()).decode()
    if not pyotp.TOTP(secret).verify(str(payload.get("code", "")), valid_window=1):
        raise HTTPException(status_code=400, detail="Invalid authenticator code")
    user.mfa_enabled = False
    user.mfa_secret_encrypted = None
    user.token_version += 1
    db.commit()
    return {"ok": True, "mfa_enabled": False}
