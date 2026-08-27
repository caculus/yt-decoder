"""Tests for minimal web UI (Proposal A)."""

from pathlib import Path
from unittest.mock import patch

import pytest

pytest.importorskip("httpx")
pytest.importorskip("starlette")

from starlette.testclient import TestClient

from yt_decoder.types import ImportResult
from yt_decoder.web.app import create_app
from yt_decoder.web.jobs import JobManager


def test_health_and_config(tmp_path: Path) -> None:
    app = create_app(outdir=tmp_path)
    client = TestClient(app)
    health = client.get("/api/health").json()
    assert health["ok"] is True
    assert health["busy"] is False
    config = client.get("/api/config").json()
    assert config["outdir"] == str(tmp_path)


def test_index_served(tmp_path: Path) -> None:
    app = create_app(outdir=tmp_path)
    client = TestClient(app)
    res = client.get("/")
    assert res.status_code == 200
    assert "yt-decoder" in res.text


def test_import_rejects_invalid_url(tmp_path: Path) -> None:
    app = create_app(outdir=tmp_path)
    client = TestClient(app)
    res = client.post("/api/import", json={"url": "https://example.com/x"})
    assert res.status_code == 400
    assert res.json()["error"] == "invalid_url"


@patch("yt_decoder.web.jobs.run_import")
def test_import_job_sse_done(mock_run, tmp_path: Path) -> None:
    mock_run.return_value = ImportResult(
        stem="demo-abc123",
        json_path=tmp_path / "output" / "demo-abc123.json",
        audio_path=tmp_path / "workdir" / "demo-abc123.m4a",
        caption_kind="manual",
        turns_count=3,
    )
    app = create_app(outdir=tmp_path)
    client = TestClient(app)
    start = client.post(
        "/api/import",
        json={"url": "https://www.youtube.com/watch?v=abc123", "skip_translate": True},
    )
    assert start.status_code == 200
    job_id = start.json()["job_id"]

    with client.stream("GET", f"/api/import/{job_id}/events") as stream:
        body = "".join(stream.iter_text())
    assert "done" in body
    assert "demo-abc123" in body
    mock_run.assert_called_once()


@patch("yt_decoder.web.jobs.run_import")
def test_busy_rejects_second_job(mock_run, tmp_path: Path) -> None:
    import threading

    gate = threading.Event()

    def slow_import(url, options):
        gate.wait(timeout=5)
        return ImportResult(
            stem="x-abc123",
            json_path=tmp_path / "x.json",
            audio_path=tmp_path / "x.m4a",
            caption_kind="manual",
            turns_count=1,
        )

    mock_run.side_effect = slow_import
    app = create_app(outdir=tmp_path)
    client = TestClient(app)
    first = client.post("/api/import", json={"url": "https://www.youtube.com/watch?v=abc123"})
    assert first.status_code == 200
    second = client.post("/api/import", json={"url": "https://www.youtube.com/watch?v=def456"})
    assert second.status_code == 409
    assert second.json()["error"] == "busy"
    gate.set()


def test_job_manager_busy_flag(tmp_path: Path) -> None:
    mgr = JobManager(outdir=tmp_path)
    assert mgr.busy() is False
