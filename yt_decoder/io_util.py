"""Shared stderr logging and file publish helpers."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path


def log_stage(stage: str, message: str) -> None:
    print(f"[{stage}] {message}", file=sys.stderr, flush=True)


def publish_audio_copy(audio_path: Path, uploads_dir: Path) -> Path:
    """Keep a copy in uploads/ (yingtingjun import convention)."""
    uploads_dir.mkdir(parents=True, exist_ok=True)
    uploads_copy = uploads_dir / audio_path.name
    if uploads_copy.resolve() != audio_path.resolve():
        shutil.copy2(audio_path, uploads_copy)
    return uploads_copy
