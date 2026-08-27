"""VTT parsing tests."""

from pathlib import Path

from yt_decoder.captions import ensure_sentence_punctuation, parse_vtt

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_sample_vtt() -> None:
    turns = parse_vtt(FIXTURES / "sample.vtt")
    assert len(turns) == 6
    assert turns[0].text == "Oh, that doesn't have a cell in it."
    assert turns[0].speaker == "SPEAKER_01"
    assert turns[0].start == 0.0
    assert turns[0].end == 2.02


def test_parse_dirty_vtt_merges_duplicates_and_strips_html() -> None:
    turns = parse_vtt(FIXTURES / "sample_dirty.vtt")
    assert len(turns) == 2
    assert "Hello" in turns[0].text
    assert "<" not in turns[0].text
    assert turns[1].text == "This is a test."


def test_ensure_sentence_punctuation() -> None:
    assert ensure_sentence_punctuation("hello").endswith(".")
    assert ensure_sentence_punctuation("Really?") == "Really?"
