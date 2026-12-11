"""Music21 score construction and MusicXML export for Autonote."""

from collections.abc import Sequence
from pathlib import Path
import tempfile

from music21 import clef, key, meter, note, stream, tempo

from autonote.transcription import NoteEvent


def parse_key_signature(key_signature: str) -> key.Key:
    """Convert a UI key signature label (e.g. 'C Major', 'Bb Major') to a Music21 Key."""
    parts = key_signature.strip().split()
    if len(parts) != 2:
        raise ValueError(f"Invalid key signature format: '{key_signature}'")

    tonic, mode = parts[0], parts[1].lower()
    if len(tonic) > 1 and tonic[1] == "b":
        tonic = f"{tonic[0]}-{tonic[2:]}"

    return key.Key(tonic, mode)


def estimate_quarter_note_beats(note_event: NoteEvent, bpm: float) -> float:
    """Map a NoteEvent duration to the nearest eighth-note (0.5 beat) increment."""
    quarter_seconds = 60.0 / float(bpm)
    duration_seconds = max(0.0, note_event.end_time - note_event.start_time)
    beats = round((duration_seconds / quarter_seconds) * 2.0) / 2.0
    return float(max(0.5, beats))


def quantize_onset_beats(start_time: float, origin_time: float, bpm: float) -> float:
    """Map a note onset time (relative to origin_time) to the 0.5-beat grid."""
    quarter_seconds = 60.0 / float(bpm)
    elapsed_seconds = max(0.0, start_time - origin_time)
    return float(round((elapsed_seconds / quarter_seconds) * 2.0) / 2.0)


def note_events_to_score(
    note_events: Sequence[NoteEvent],
    key_signature: str,
    time_signature: str,
    bpm: float | int,
) -> stream.Score:
    """Convert detected NoteEvent objects into a single-staff Music21 Score."""
    score = stream.Score()
    part = stream.Part()

    part.append(clef.TrebleClef())
    part.append(parse_key_signature(key_signature))
    part.append(meter.TimeSignature(time_signature))
    part.append(tempo.MetronomeMark(number=float(bpm)))

    origin_time = note_events[0].start_time if note_events else 0.0
    for event in note_events:
        m21_note = note.Note(
            event.midi_note,
            quarterLength=estimate_quarter_note_beats(event, float(bpm)),
        )
        if (
            m21_note.pitch.accidental is not None
            and m21_note.pitch.accidental.name == "natural"
        ):
            m21_note.pitch.accidental = None
        onset_beats = quantize_onset_beats(event.start_time, origin_time, float(bpm))
        part.insert(onset_beats, m21_note)

    part.makeMeasures(inPlace=True)
    score.append(part)
    return score


def export_musicxml(score: stream.Score, stem: str = "score") -> str:
    """Write a Music21 Score to a temporary .musicxml file and return its path."""
    output_dir = Path(tempfile.mkdtemp(prefix="autonote_musicxml_"))
    output_path = output_dir / f"{stem}_score.musicxml"
    written_path = score.write("musicxml", fp=str(output_path))
    return str(written_path)
