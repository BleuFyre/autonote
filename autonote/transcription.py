"""Audio-to-note transcription using Spotify Basic Pitch."""

from dataclasses import dataclass
from pathlib import Path
import tempfile

_NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


@dataclass(frozen=True)
class NoteEvent:
    """Single detected note event from Basic Pitch."""

    midi_note: int
    note_name: str
    start_time: float
    end_time: float
    confidence: float


@dataclass(frozen=True)
class TranscriptionResult:
    """Result of audio-to-note transcription."""

    note_events: list[NoteEvent]
    midi_path: str


def midi_to_note_name(midi_note: int) -> str:
    """Return a basic MIDI pitch label (e.g. 60 -> 'C4')."""
    octave = (midi_note // 12) - 1
    pitch_class = _NOTE_NAMES[midi_note % 12]
    return f"{pitch_class}{octave}"


def transcribe_audio(audio_path: str | None) -> TranscriptionResult:
    """Run Basic Pitch on an audio file and return detected notes and a MIDI path.

    Generated MIDI files are written to a temporary directory so original audio
    recordings are never modified or overwritten.
    """
    if not audio_path:
        raise ValueError("No audio file provided.")

    source_path = Path(audio_path)
    if not source_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    try:
        from basic_pitch.inference import predict

        _, midi_data, raw_note_events = predict(str(source_path))
    except Exception as exc:
        raise RuntimeError(f"Failed to transcribe '{source_path.name}': {exc}") from exc

    note_events = [
        NoteEvent(
            midi_note=int(pitch),
            note_name=midi_to_note_name(int(pitch)),
            start_time=round(float(start), 3),
            end_time=round(float(end), 3),
            confidence=round(float(amplitude), 3),
        )
        for start, end, pitch, amplitude, *_ in raw_note_events
    ]
    note_events.sort(key=lambda note: (note.start_time, note.midi_note))

    output_dir = Path(tempfile.mkdtemp(prefix="autonote_midi_"))
    midi_path = output_dir / f"{source_path.stem}_detected.mid"
    midi_data.write(str(midi_path))

    return TranscriptionResult(note_events=note_events, midi_path=str(midi_path))
