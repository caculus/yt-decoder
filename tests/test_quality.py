"""Caption quality warning tests."""

from yt_decoder.captions import Turn
from yt_decoder.probe import CaptionTrack
from yt_decoder.quality import caption_quality_warnings


def test_auto_caption_warns() -> None:
    track = CaptionTrack(lang="en", kind="auto", name="English (auto-generated)", lang_code="en")
    turns = [Turn(speaker="SPEAKER_01", start=0.0, end=2.0, text="Hello world.")]
    warnings = caption_quality_warnings(track, turns)
    assert any("自動字幕" in w for w in warnings)


def test_manual_caption_minimal_warnings() -> None:
    track = CaptionTrack(lang="en", kind="manual", name="English", lang_code="en")
    turns = [
        Turn(speaker="SPEAKER_01", start=0.0, end=3.0, text="This is a longer sentence.")
    ]
    warnings = caption_quality_warnings(track, turns)
    assert not any("自動字幕" in w for w in warnings)
