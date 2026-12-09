from pathlib import Path
from typing import Any
from yt_dlp import YoutubeDL
from .base import MediaEngine
from ..config import settings

class YtDlpEngine(MediaEngine):
    name = "yt-dlp"

    def extract(self, url: str) -> dict[str, Any]:
        options = {
            "quiet": True, "no_warnings": True, "skip_download": True,
            "noplaylist": True, "socket_timeout": 20, "retries": 1,
            "ignoreerrors": False, "proxy": settings.egress_proxy or None,
        }
        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)
        if not info:
            raise RuntimeError("解析器未返回媒体信息")
        formats = []
        for item in (info.get("formats") or []):
            if not item.get("format_id"):
                continue
            formats.append({
                "format_id": str(item.get("format_id")),
                "ext": item.get("ext"),
                "height": item.get("height"),
                "width": item.get("width"),
                "filesize": item.get("filesize") or item.get("filesize_approx"),
                "vcodec": item.get("vcodec"),
                "acodec": item.get("acodec"),
                "format_note": item.get("format_note"),
            })
        formats.sort(key=lambda f: (f.get("height") or 0, bool(f.get("acodec") and f.get("acodec") != "none")), reverse=True)
        return {
            "id": info.get("id"), "title": info.get("title"),
            "thumbnail": info.get("thumbnail"), "duration": info.get("duration"),
            "uploader": info.get("uploader"), "extractor": info.get("extractor"),
            "webpage_url": info.get("webpage_url"), "formats": formats[:80],
        }

    def download(self, url: str, output_dir: Path, *, max_height: int | None = None,
                 audio_only: bool = False, max_filesize: int | None = None) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        if audio_only:
            fmt = "bestaudio/best"
        elif max_height:
            fmt = f"bestvideo[height<={max_height}]+bestaudio/best[height<={max_height}]/best"
        else:
            fmt = "bestvideo+bestaudio/best"
        options = {
            "quiet": True, "no_warnings": True, "noplaylist": True,
            "outtmpl": str(output_dir / "%(title).120B-%(id)s.%(ext)s"),
            "format": fmt, "merge_output_format": "mp4",
            "restrictfilenames": True, "socket_timeout": 30,
            "retries": 2, "overwrites": False, "proxy": settings.egress_proxy or None,
            "max_filesize": max_filesize,
        }
        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            if not info:
                raise RuntimeError("下载器未返回媒体信息")
        files = [p for p in output_dir.iterdir()
                 if p.is_file() and not p.name.endswith((".part", ".ytdl"))]
        if not files:
            raise RuntimeError("下载器没有生成文件")
        return max(files, key=lambda p: p.stat().st_mtime)
