"""Unit tests for autonote.notation."""

from pathlib import Path
from music21 import clef, converter, key, meter, note, stream, tempo

from autonote.notation import export_musicxml, note_events_to_score
from autonote.transcription import NoteEvent


def _make_quarter_note_events(midi_pitches: list[int]) -> list[NoteEvent]:
    """Build mocked NoteEvents spaced at ~0.5s (120 BPM quarter notes)."""
    events: list[NoteEvent] = []
    for idx, pitch in enumerate(midi_pitches):
        start = idx * 0.5
        end = start + 0.48
        events.append(
            NoteEvent(
                midi_note=pitch,
                note_name="",
                start_time=start,
                end_time=end,
                confidence=0.7,
            )
        )
    return events


def test_note_events_to_score_applies_metadata_and_pitches() -> None:
    """Converts MIDI pitches and applies clef, key, time signature, and tempo."""
    events = _make_quarter_note_events([60, 62, 64, 65])
    score = note_events_to_score(
        events,
        key_signature="C Major",
        time_signature="4/4",
        bpm=120,
    )

    parts = list(score.parts)
    assert len(parts) == 1
    part = parts[0]

    measures = part.getElementsByClass(stream.Measure)
    assert len(measures) == 1

    first_measure = measures[0]
    assert first_measure.getElementsByClass(clef.TrebleClef)
    ks = first_measure.getElementsByClass(key.Key)[0]
    assert ks.tonic.name == "C"
    assert ks.mode == "major"
    ts = first_measure.getElementsByClass(meter.TimeSignature)[0]
    assert ts.ratioString == "4/4"
    mm = first_measure.getElementsByClass(tempo.MetronomeMark)[0]
    assert mm.number == 120.0

    notes = list(part.recurse().notes)
    assert [n.pitch.midi for n in notes] == [60, 62, 64, 65]
    assert all(n.quarterLength == 1.0 for n in notes)


def test_eight_quarter_notes_produce_two_measures() -> None:
    """Eight quarter notes in 4/4 produce two 4-beat measures."""
    c_major_scale = [60, 62, 64, 65, 67, 69, 71, 72]
    events = _make_quarter_note_events(c_major_scale)
    score = note_events_to_score(
        events,
        key_signature="C Major",
        time_signature="4/4",
        bpm=120,
    )

    measures = list(score.parts[0].getElementsByClass(stream.Measure))
    assert len(measures) == 2
    assert len(list(measures[0].getElementsByClass(note.Note))) == 4
    assert len(list(measures[1].getElementsByClass(note.Note))) == 4


def test_export_musicxml_creates_valid_file() -> None:
    """Exports a Music21 Score to a readable .musicxml file."""
    events = _make_quarter_note_events([60, 62, 64, 65, 67, 69, 71, 72])
    score = note_events_to_score(
        events,
        key_signature="C Major",
        time_signature="4/4",
        bpm=120,
    )

    xml_path = Path(export_musicxml(score, stem="test1"))
    assert xml_path.is_file()
    assert xml_path.suffix == ".musicxml"

    parsed = converter.parse(str(xml_path))
    parsed_notes = list(parsed.recurse().notes)
    assert [n.pitch.midi for n in parsed_notes] == [60, 62, 64, 65, 67, 69, 71, 72]


def test_c_major_scale_has_no_unnecessary_natural_accidentals() -> None:
    """Eight C major scale notes in 4/4 should not emit <accidental> tags."""
    events = _make_quarter_note_events([60, 62, 64, 65, 67, 69, 71, 72])
    score = note_events_to_score(
        events,
        key_signature="C Major",
        time_signature="4/4",
        bpm=120,
    )

    for m21_note in score.recurse().notes:
        assert m21_note.pitch.accidental is None

    xml_path = Path(export_musicxml(score, stem="test1_no_naturals"))
    xml_text = xml_path.read_text(encoding="utf-8")
    assert "<accidental>" not in xml_text
