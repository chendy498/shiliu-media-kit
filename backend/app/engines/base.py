from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

class MediaEngine(ABC):
    name: str

    @abstractmethod
    def extract(self, url: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def download(self, url: str, output_dir: Path, *, max_height: int | None = None,
                 audio_only: bool = False, max_filesize: int | None = None) -> Path:
        raise NotImplementedError
