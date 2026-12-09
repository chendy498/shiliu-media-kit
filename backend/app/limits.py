import hashlib
from redis import Redis
from .config import settings

redis_client = Redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=2)
_RATE_LIMIT_SCRIPT = redis_client.register_script(
    "local n = redis.call('INCR', KEYS[1]); "
    "if n == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]); end; "
    "return n"
)

def enforce_rate_limit(scope: str, identity: str, limit: int, window_seconds: int):
    key_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:32]
    key = f"ratelimit:{scope}:{key_id}"
    try:
        count = int(_RATE_LIMIT_SCRIPT(keys=[key], args=[window_seconds]))
    except Exception:
        # Authentication endpoints fail closed if the rate-limit service is unavailable.
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="安全服务暂不可用，请稍后重试")
    if count > limit:
        from fastapi import HTTPException
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")
