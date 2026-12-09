from pydantic import BaseModel, Field, HttpUrl, EmailStr, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Any

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    totp_code: str | None = Field(default=None, min_length=6, max_length=8)

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ParseRequest(BaseModel):
    url: HttpUrl

class BulkParseRequest(BaseModel):
    urls: list[HttpUrl] = Field(min_length=1, max_length=20)

class TaskResponse(BaseModel):
    id: UUID
    status: str
    source_url: str
    platform: str | None = None
    result: dict[str, Any] | None = None
    error: str | None = None
    download_status: str = "not_requested"
    file_name: str | None = None
    download_error: str | None = None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class DownloadRequest(BaseModel):
    max_height: int | None = Field(default=None, ge=144, le=4320)
    audio_only: bool = False

class AdminUserUpdate(BaseModel):
    is_active: bool
    role: str | None = Field(default=None, pattern="^(user|admin)$")
