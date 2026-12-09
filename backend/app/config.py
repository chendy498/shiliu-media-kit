from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://shiliu:change-this-password@db:5432/shiliu"
    redis_url: str = "redis://redis:6379/0"
    cors_origins: str = "http://localhost:3000"
    max_bulk_urls: int = 20
    task_ttl_hours: int = 24
    app_env: str = "development"
    jwt_secret: str = "development-only-change-me-before-deploy"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    cookie_secure: bool = False
    admin_email: str = ""
    admin_password: str = ""
    registration_enabled: bool = True
    public_base_url: str = 'http://localhost:8000'
    egress_proxy: str = ''
    storage_quota_bytes: int = 5368709120
    smtp_host: str = ''
    smtp_port: int = 587
    smtp_user: str = ''
    smtp_password: str = ''
    smtp_from: str = ''
    smtp_starttls: bool = True
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
