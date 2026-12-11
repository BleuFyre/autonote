"""Unit tests for autonote.notation."""

from pathlib import Path
from music21 import clef, converter, key, meter, note, stream, tempo

from autonote.notation import (
    estimate_quarter_note_beats,
    export_musicxml,
    note_events_to_score,
    quantize_onset_beats,
)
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


def test_quarter_and_eighth_note_durations_with_timing_deviations() -> None:
    """Quarter (~0.429s) and eighth (~0.214s) notes at 140 BPM tolerate jitter."""
    quarter = NoteEvent(67, "G4", start_time=0.0, end_time=0.41, confidence=0.7)
    eighth = NoteEvent(69, "A4", start_time=0.43, end_time=0.66, confidence=0.7)
    short_eighth = NoteEvent(71, "B4", start_time=0.65, end_time=0.81, confidence=0.7)

    assert estimate_quarter_note_beats(quarter, 140) == 1.0
    assert estimate_quarter_note_beats(eighth, 140) == 0.5
    assert estimate_quarter_note_beats(short_eighth, 140) == 0.5


def test_onset_quantization_to_eighth_note_grid() -> None:
    """Onset times snap to 0.5-beat grid positions relative to the first note."""
    origin = 0.64
    # At 140 BPM, 0.5 beat = ~0.214s, 1.0 beat = ~0.429s, 1.5 beats = ~0.643s
    assert quantize_onset_beats(0.64, origin, 140) == 0.0
    assert quantize_onset_beats(0.86, origin, 140) == 0.5
    assert quantize_onset_beats(1.06, origin, 140) == 1.0
    assert quantize_onset_beats(1.29, origin, 140) == 1.5


def test_six_eighth_notes_fill_one_three_four_measure() -> None:
    """Six eighth notes at 140 BPM fill exactly one 3/4 measure."""
    eighth_sec = 60.0 / 140.0 / 2.0
    events = [
        NoteEvent(
            midi_note=67 + idx,
            note_name="",
            start_time=idx * eighth_sec,
            end_time=(idx + 1) * eighth_sec - 0.01,
            confidence=0.7,
        )
        for idx in range(6)
    ]

    score = note_events_to_score(events, "G Major", "3/4", 140)
    measures = list(score.parts[0].getElementsByClass(stream.Measure))
    assert len(measures) == 1
    m_notes = list(measures[0].getElementsByClass(note.Note))
    assert len(m_notes) == 6
    assert all(n.quarterLength == 0.5 for n in m_notes)


def test_mixed_quarter_and_eighth_notes_in_g_major_three_four() -> None:
    """Mixed quarter/eighth notes group across 3/4 measures with G major spelling."""
    quarter_sec = 60.0 / 140.0
    eighth_sec = quarter_sec / 2.0
    # Measure 1 (3 beats): Q (1.0) + E (0.5) + E (0.5) + Q (1.0) = 3.0 beats
    # Measure 2 (3 beats): Q (1.0) + Q (1.0) + Q (1.0) = 3.0 beats
    specs = [
        (67, 0.0, quarter_sec),  # G4 Q
        (69, quarter_sec, quarter_sec + eighth_sec),  # A4 E
        (71, quarter_sec + eighth_sec, 2 * quarter_sec),  # B4 E
        (66, 2 * quarter_sec, 3 * quarter_sec),  # F#4 Q
        (67, 3 * quarter_sec, 4 * quarter_sec),  # G4 Q
        (71, 4 * quarter_sec, 5 * quarter_sec),  # B4 Q
        (74, 5 * quarter_sec, 6 * quarter_sec),  # D5 Q
    ]
    events = [
        NoteEvent(midi, "", start, end - 0.01, 0.7) for midi, start, end in specs
    ]

    score = note_events_to_score(events, "G Major", "3/4", 140)
    measures = list(score.parts[0].getElementsByClass(stream.Measure))
    assert len(measures) == 2

    ks = measures[0].getElementsByClass(key.Key)[0]
    assert ks.tonic.name == "G"
    assert ks.mode == "major"

    m1_notes = list(measures[0].getElementsByClass(note.Note))
    m2_notes = list(measures[1].getElementsByClass(note.Note))
    assert [n.quarterLength for n in m1_notes] == [1.0, 0.5, 0.5, 1.0]
    assert [n.nameWithOctave for n in m1_notes] == ["G4", "A4", "B4", "F#4"]
    assert [n.quarterLength for n in m2_notes] == [1.0, 1.0, 1.0]
