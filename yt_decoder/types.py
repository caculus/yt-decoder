"""Import option and result types."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ImportOptions:
    outdir: Path
    mode: str = "auto"
    caption_pref: str = "manual_first"
    skip_translate: bool = False
    max_duration_sec: int = 2700
    yingtingjun_root: Path | None = None


@dataclass
class ImportResult:
    stem: str
    json_path: Path
    audio_path: Path
    caption_kind: str
    turns_count: int
