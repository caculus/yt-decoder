"""Whisper fallback integration tests."""

import json
from pathlib import Path
from unittest.mock import patch

from yt_decoder.import_video import ImportOptions, run_import


def _fake_transcribe(audio_path, outdir, workdir, **kwargs):
    outdir = Path(outdir)
    workdir = Path(workdir)
    outdir.mkdir(parents=True, exist_ok=True)
    workdir.mkdir(parents=True, exist_ok=True)
    stem = audio_path.stem
    # Simulate leftover m4a that would duplicate the library entry
    leftover = workdir / f"{stem}.m4a"
    leftover.write_bytes(b"\x00")
    (workdir / f"{stem}.work.wav").write_bytes(b"\x00\x00")
    payload = {
        "language": "en",
        "bilingual": True,
        "text": "Hello.",
        "turns": [
            {
                "speaker": "SPEAKER_01",
                "start": 0.0,
                "end": 1.0,
                "text": "Hello.",
                "text_zh": "",
                "words": [],
            }
        ],
    }
    (outdir / f"{stem}.json").write_text(json.dumps(payload), encoding="utf-8")


@patch("yt_decoder.whisper_path.run_yingtingjun_transcribe", side_effect=_fake_transcribe)
@patch("yt_decoder.whisper_path.download_audio")
@patch("yt_decoder.import_video.dump_json")
@patch("yt_decoder.probe.dump_json")
def test_auto_fallback_whisper(mock_probe, mock_dump, mock_audio, _transcribe, tmp_path) -> None:
    info = {
        "id": "abc123",
        "title": "No Captions",
        "duration": 60.0,
        "is_live": False,
        "subtitles": {},
        "automatic_captions": {},
    }
    mock_probe.return_value = info
    mock_dump.return_value = info

    def _audio(url, dest):
        path = Path(dest).with_suffix(".m4a")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"\x00")
        return path

    mock_audio.side_effect = _audio

    options = ImportOptions(
        outdir=tmp_path,
        mode="auto",
        skip_translate=True,
        yingtingjun_root=tmp_path / "fake-ytj",
    )
    result = run_import("https://www.youtube.com/watch?v=abc123", options)

    assert result.caption_kind == "whisper"
    assert result.turns_count == 1
    assert result.audio_path.name.endswith(".work.wav")
    assert not (tmp_path / "workdir" / f"{result.stem}.m4a").exists()
    assert (tmp_path / "uploads" / f"{result.stem}.m4a").exists()
    data = json.loads(result.json_path.read_text(encoding="utf-8"))
    assert data["source"]["type"] == "youtube_whisper"
