"""Tests for the Autonote Gradio UI and placeholder callback."""

from pathlib import Path
import gradio as gr

from autonote.config import DEFAULT_BPM, DEFAULT_KEY_SIGNATURE, DEFAULT_TIME_SIGNATURE
from autonote.ui import build_ui, handle_transcribe_placeholder


def test_build_ui_returns_blocks() -> None:
    """build_ui returns a Gradio Blocks instance."""
    demo = build_ui()
    assert isinstance(demo, gr.Blocks)


def test_placeholder_requires_audio() -> None:
    """Placeholder rejects missing audio input."""
    msg = handle_transcribe_placeholder(
        None,
        DEFAULT_KEY_SIGNATURE,
        DEFAULT_TIME_SIGNATURE,
        DEFAULT_BPM,
    )
    assert "Please record audio or upload an audio file" in msg


def test_placeholder_validates_bpm(tmp_path: Path) -> None:
    """Placeholder rejects out-of-range BPM values."""
    dummy_audio = tmp_path / "sample.wav"
    dummy_audio.write_bytes(b"RIFF")

    msg = handle_transcribe_placeholder(
        str(dummy_audio),
        DEFAULT_KEY_SIGNATURE,
        DEFAULT_TIME_SIGNATURE,
        999,
    )
    assert "tempo between" in msg


def test_placeholder_accepts_valid_inputs() -> None:
    """Placeholder accepts an existing sample recording and echoes settings."""
    sample_file = Path("audio_tests/autonote test 1.m4a")
    assert sample_file.is_file()

    msg = handle_transcribe_placeholder(
        str(sample_file),
        "G Major",
        "3/4",
        96,
    )
    assert "autonote test 1.m4a" in msg
    assert "G Major" in msg
    assert "3/4" in msg
    assert "96 BPM" in msg
    assert "not implemented yet" in msg.lower()
