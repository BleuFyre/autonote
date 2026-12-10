"""Mocked unit tests for autonote.transcription."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from autonote.transcription import midi_to_note_name, transcribe_audio


def test_midi_to_note_name() -> None:
    """Converts MIDI pitch numbers to basic chromatic pitch labels."""
    assert midi_to_note_name(60) == "C4"
    assert midi_to_note_name(69) == "A4"
    assert midi_to_note_name(61) == "C#4"
    assert midi_to_note_name(21) == "A0"


def test_transcribe_audio_rejects_empty_path() -> None:
    """Raises ValueError when no audio path is given."""
    try:
        transcribe_audio(None)
    except ValueError as exc:
        assert "No audio file provided" in str(exc)
    else:
        raise AssertionError("Expected ValueError for None audio_path")


def test_transcribe_audio_rejects_missing_file(tmp_path: Path) -> None:
    """Raises FileNotFoundError when audio file does not exist."""
    missing = tmp_path / "missing.m4a"
    try:
        transcribe_audio(str(missing))
    except FileNotFoundError as exc:
        assert "Audio file not found" in str(exc)
    else:
        raise AssertionError("Expected FileNotFoundError for missing file")


def test_transcribe_audio_wraps_predict_errors(tmp_path: Path) -> None:
    """Wraps Basic Pitch decoding/inference failures in RuntimeError."""
    audio_file = tmp_path / "bad.m4a"
    audio_file.write_bytes(b"not-audio")

    with patch("basic_pitch.inference.predict", side_effect=OSError("decode error")):
        try:
            transcribe_audio(str(audio_file))
        except RuntimeError as exc:
            assert "Failed to transcribe 'bad.m4a'" in str(exc)
        else:
            raise AssertionError("Expected RuntimeError when predict fails")


def test_transcribe_audio_sorts_notes_and_writes_separate_midi(tmp_path: Path) -> None:
    """Returns sorted NoteEvents and writes MIDI to a separate temp path."""
    audio_file = tmp_path / "piano.m4a"
    audio_file.write_bytes(b"audio-bytes")

    mock_midi = MagicMock()

    def _fake_write(out_path: str) -> None:
        Path(out_path).write_bytes(b"MThd")

    mock_midi.write.side_effect = _fake_write

    raw_events = [
        (0.5004, 1.0004, 64, 0.7212, None),
        (0.1001, 0.4509, 60, 0.9126, [0, 1]),
    ]

    with patch(
        "basic_pitch.inference.predict",
        return_value=({}, mock_midi, raw_events),
    ):
        result = transcribe_audio(str(audio_file))

    assert len(result.note_events) == 2
    assert result.note_events[0].midi_note == 60
    assert result.note_events[0].note_name == "C4"
    assert result.note_events[0].start_time == 0.1
    assert result.note_events[0].end_time == 0.451
    assert result.note_events[0].confidence == 0.913

    assert result.note_events[1].midi_note == 64
    assert result.note_events[1].note_name == "E4"

    midi_path = Path(result.midi_path)
    assert midi_path.is_file()
    assert midi_path.parent != audio_file.parent
    assert midi_path.name == "piano_detected.mid"
