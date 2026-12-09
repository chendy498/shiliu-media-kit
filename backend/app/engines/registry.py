from .base import MediaEngine
from .ytdlp import YtDlpEngine

_YTDLP = YtDlpEngine()

def engine_for_url(url: str) -> MediaEngine:
    # Domain allow-list is enforced by security.validate_public_url before this call.
    # Keep engine selection centralized so gallery/image adapters can be added later.
    return _YTDLP
