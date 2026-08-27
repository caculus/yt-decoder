"""URL parsing and stem naming tests."""

import pytest

from yt_decoder.util import UrlError, extract_video_id, normalize_youtube_url, sanitize_stem


@pytest.mark.parametrize(
    ("raw", "expected_id"),
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ],
)
def test_normalize_watch_urls(raw: str, expected_id: str) -> None:
    url = normalize_youtube_url(raw)
    assert extract_video_id(url) == expected_id
    assert f"v={expected_id}" in url


def test_reject_playlist() -> None:
    with pytest.raises(UrlError) as exc:
        normalize_youtube_url("https://www.youtube.com/playlist?list=PLxxx")
    assert exc.value.code == "playlist_not_supported"


def test_reject_playlist_with_video() -> None:
    url = normalize_youtube_url("https://www.youtube.com/watch?v=abc123&list=PLxxx")
    assert extract_video_id(url) == "abc123"


def test_sanitize_stem() -> None:
    stem = sanitize_stem("School Conversation!", "abc123")
    assert stem.endswith("-abc123")
    assert len(stem) <= 80
    assert " " not in stem
