"""Tests for the Autonote Gradio UI and transcribe callback."""

from pathlib import Path
from unittest.mock import patch
import gradio as gr

from autonote.config import DEFAULT_BPM, DEFAULT_KEY_SIGNATURE, DEFAULT_TIME_SIGNATURE
from autonote.transcription import NoteEvent, TranscriptionResult
from autonote.ui import build_ui, handle_transcribe


def test_build_ui_returns_blocks() -> None:
    """build_ui returns a Gradio Blocks instance."""
    demo = build_ui()
    assert isinstance(demo, gr.Blocks)


def test_handle_transcribe_requires_audio() -> None:
    """Callback rejects missing audio input."""
    status, rows, midi_path, musicxml_path = handle_transcribe(
        None,
        DEFAULT_KEY_SIGNATURE,
        DEFAULT_TIME_SIGNATURE,
        DEFAULT_BPM,
    )
    assert "Please record audio or upload an audio file" in status
    assert rows == []
    assert midi_path is None
    assert musicxml_path is None


def test_handle_transcribe_validates_bpm(tmp_path: Path) -> None:
    """Callback rejects out-of-range BPM values."""
    dummy_audio = tmp_path / "sample.wav"
    dummy_audio.write_bytes(b"RIFF")

    status, rows, midi_path, musicxml_path = handle_transcribe(
        str(dummy_audio),
        DEFAULT_KEY_SIGNATURE,
        DEFAULT_TIME_SIGNATURE,
        999,
    )
    assert "tempo between" in status
    assert rows == []
    assert midi_path is None
    assert musicxml_path is None


def test_handle_transcribe_formats_results(tmp_path: Path) -> None:
    """Callback formats mocked transcription results into table rows and MIDI path."""
    dummy_audio = tmp_path / "sample.wav"
    dummy_audio.write_bytes(b"RIFF")
    fake_midi = tmp_path / "sample_detected.mid"
    fake_midi.write_bytes(b"MThd")

    mock_result = TranscriptionResult(
        note_events=[
            NoteEvent(
                midi_note=60,
                note_name="C4",
                start_time=0.1,
                end_time=0.6,
                confidence=0.85,
            )
        ],
        midi_path=str(fake_midi),
    )

    with patch("autonote.ui.transcribe_audio", return_value=mock_result):
        status, rows, midi_path, musicxml_path = handle_transcribe(
            str(dummy_audio),
            "G Major",
            "3/4",
            96,
        )

    assert "Detected 1 note(s)" in status
    assert "G Major" in status
    assert "3/4" in status
    assert "96 BPM" in status
    assert rows == [[60, "C4", 0.1, 0.6, 0.85]]
    assert midi_path == str(fake_midi)
    assert musicxml_path is not None
    assert Path(musicxml_path).is_file()
    assert musicxml_path.endswith(".musicxml")
