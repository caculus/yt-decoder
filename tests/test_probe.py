"""probe.py unit tests."""

from unittest.mock import patch

import pytest

from yt_decoder.errors import ProbeError
from yt_decoder.probe import CaptionTrack, pick_caption_track, probe_url


def test_pick_manual_first() -> None:
    tracks = [
        CaptionTrack(lang="en", kind="auto", name="English (auto-generated)", lang_code="en"),
        CaptionTrack(lang="en", kind="manual", name="English", lang_code="en"),
    ]
    picked = pick_caption_track(tracks, "manual_first")
    assert picked is not None
    assert picked.kind == "manual"


def test_pick_manual_only_missing() -> None:
    tracks = [CaptionTrack(lang="en", kind="auto", name="English (auto-generated)", lang_code="en")]
    assert pick_caption_track(tracks, "manual_only") is None


@patch("yt_decoder.probe.dump_json")
def test_probe_url_extracts_tracks(mock_dump) -> None:
    mock_dump.return_value = {
        "id": "abc123",
        "title": "Test Video",
        "duration": 120.0,
        "is_live": False,
        "subtitles": {
            "en": [{"name": "English", "ext": "vtt"}],
        },
        "automatic_captions": {
            "en": [{"name": "English (auto-generated)", "ext": "vtt"}],
        },
    }
    result = probe_url("https://www.youtube.com/watch?v=abc123")
    assert result.ok is True
    assert result.video_id == "abc123"
    assert result.title == "Test Video"
    assert result.recommended == "manual_en"
    assert len(result.caption_tracks) == 2


@patch("yt_decoder.probe.dump_json")
def test_probe_rejects_live(mock_dump) -> None:
    mock_dump.return_value = {"duration": 60, "is_live": True}
    with pytest.raises(ProbeError) as exc:
        probe_url("https://www.youtube.com/watch?v=abc123")
    assert exc.value.code == "live_stream"


@patch("yt_decoder.probe.dump_json")
def test_probe_rejects_too_long(mock_dump) -> None:
    mock_dump.return_value = {
        "id": "abc123",
        "title": "Long",
        "duration": 5000.0,
        "is_live": False,
        "subtitles": {},
        "automatic_captions": {},
    }
    with pytest.raises(ProbeError) as exc:
        probe_url("https://www.youtube.com/watch?v=abc123", max_duration_sec=2700)
    assert exc.value.code == "too_long"
