"""Integration tests for import flow (mocked yt-dlp)."""

from pathlib import Path
from unittest.mock import patch

import pytest

from yt_decoder.errors import ProbeError
from yt_decoder.import_video import ImportOptions, run_import

FIXTURES = Path(__file__).parent / "fixtures"

MOCK_INFO = {
    "id": "abc123",
    "title": "School Conversation",
    "duration": 120.0,
    "is_live": False,
    "subtitles": {
        "en": [{"name": "English", "ext": "vtt"}],
    },
    "automatic_captions": {},
}


def _fake_download_caption(url: str, track, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text((FIXTURES / "sample.vtt").read_text(encoding="utf-8"), encoding="utf-8")
    return dest


def _fake_download_audio(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    path = dest.with_suffix(".m4a")
    path.write_bytes(b"\x00\x00")
    return path


@patch("yt_decoder.import_video.translate_turns")
@patch("yt_decoder.import_video.download_audio", side_effect=_fake_download_audio)
@patch("yt_decoder.import_video.download_caption", side_effect=_fake_download_caption)
@patch("yt_decoder.import_video.dump_json", return_value=MOCK_INFO)
@patch("yt_decoder.probe.dump_json", return_value=MOCK_INFO)
def test_run_import_caption_path(mock_probe_dump, mock_dump, _cap, _aud, mock_translate, tmp_path) -> None:
    options = ImportOptions(outdir=tmp_path, skip_translate=True)
    result = run_import("https://www.youtube.com/watch?v=abc123", options)

    assert result.stem.endswith("-abc123")
    assert result.turns_count == 6
    assert result.json_path.is_file()
    assert result.audio_path.is_file()
    mock_translate.assert_not_called()

    payload = result.json_path.read_text(encoding="utf-8")
    assert '"bilingual": true' in payload
    assert '"source"' in payload
    assert (tmp_path / "output" / f"{result.stem}.caption.vtt").is_file()


@patch("yt_decoder.import_video.run_whisper_import")
@patch("yt_decoder.import_video.dump_json")
@patch("yt_decoder.probe.dump_json")
def test_run_import_no_caption_auto_falls_back(mock_probe, mock_dump, mock_whisper, tmp_path) -> None:
    mock_probe.return_value = {
        "id": "abc123",
        "title": "No Subs",
        "duration": 60.0,
        "is_live": False,
        "subtitles": {},
        "automatic_captions": {},
    }
    mock_dump.return_value = mock_probe.return_value
    from yt_decoder.types import ImportResult

    mock_whisper.return_value = ImportResult(
        stem="no-subs-abc123",
        json_path=tmp_path / "output" / "x.json",
        audio_path=tmp_path / "workdir" / "x.m4a",
        caption_kind="whisper",
        turns_count=1,
    )
    options = ImportOptions(outdir=tmp_path, mode="auto", skip_translate=True)
    run_import("https://www.youtube.com/watch?v=abc123", options)
    mock_whisper.assert_called_once()


@patch("yt_decoder.import_video.dump_json")
@patch("yt_decoder.probe.dump_json")
def test_run_import_no_caption_mode_caption_errors(mock_probe, mock_dump, tmp_path) -> None:
    mock_probe.return_value = {
        "id": "abc123",
        "title": "No Subs",
        "duration": 60.0,
        "is_live": False,
        "subtitles": {},
        "automatic_captions": {},
    }
    mock_dump.return_value = mock_probe.return_value
    options = ImportOptions(outdir=tmp_path, mode="caption", skip_translate=True)
    with pytest.raises(ProbeError) as exc:
        run_import("https://www.youtube.com/watch?v=abc123", options)
    assert exc.value.code == "no_caption"
