"""export.py unit tests."""

from yt_decoder.export import build_source_metadata, build_transcript_payload


def test_build_transcript_payload_shape() -> None:
    turns = [
        {
            "speaker": "SPEAKER_01",
            "start": 0.0,
            "end": 2.0,
            "text": "Hello world.",
            "text_zh": "你好。",
            "words": [],
        }
    ]
    payload = build_transcript_payload(turns)
    assert payload["language"] == "en"
    assert payload["bilingual"] is True
    assert payload["text"] == "Hello world."
    assert len(payload["turns"]) == 1
    assert payload["turns"][0]["text_zh"] == "你好。"


def test_build_source_metadata() -> None:
    meta = build_source_metadata(
        source_type="youtube_caption",
        url="https://www.youtube.com/watch?v=abc",
        video_id="abc",
        title="Test",
        duration_sec=120.0,
        caption_kind="manual",
        caption_format="vtt",
    )
    assert meta["tool"] == "yt-decoder"
    assert meta["caption"]["kind"] == "manual"
    assert "imported_at" in meta
