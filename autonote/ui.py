"""Gradio user interface for Autonote."""

from pathlib import Path
import gradio as gr

from autonote.config import (
    DEFAULT_BPM,
    DEFAULT_KEY_SIGNATURE,
    DEFAULT_TIME_SIGNATURE,
    KEY_SIGNATURES,
    MAX_BPM,
    MIN_BPM,
    TIME_SIGNATURES,
)
from autonote.notation import export_musicxml, note_events_to_score
from autonote.transcription import transcribe_audio

NOTE_TABLE_HEADERS = [
    "MIDI Note",
    "Note Name",
    "Start (s)",
    "End (s)",
    "Confidence",
]


def handle_transcribe(
    audio_path: str | None,
    key_signature: str,
    time_signature: str,
    bpm: float | int | None,
) -> tuple[str, list[list[int | float | str]], str | None, str | None]:
    """Run Basic Pitch transcription and MusicXML export for the Gradio UI."""
    if not audio_path:
        return (
            "Please record audio or upload an audio file before transcribing.",
            [],
            None,
            None,
        )

    if bpm is None or not (MIN_BPM <= float(bpm) <= MAX_BPM):
        return (
            f"Please enter a tempo between {MIN_BPM} and {MAX_BPM} BPM.",
            [],
            None,
            None,
        )

    try:
        result = transcribe_audio(audio_path)
        score = note_events_to_score(
            result.note_events,
            key_signature=key_signature,
            time_signature=time_signature,
            bpm=bpm,
        )
        musicxml_path = export_musicxml(score, stem=Path(audio_path).stem)
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        return str(exc), [], None, None

    rows: list[list[int | float | str]] = [
        [
            note.midi_note,
            note.note_name,
            note.start_time,
            note.end_time,
            note.confidence,
        ]
        for note in result.note_events
    ]
    status = (
        f"Detected {len(result.note_events)} note(s) in '{Path(audio_path).name}' "
        f"(Settings: {key_signature}, {time_signature}, {int(bpm)} BPM)."
    )
    return status, rows, result.midi_path, musicxml_path


def build_ui() -> gr.Blocks:
    """Create and return the Gradio Blocks application."""
    with gr.Blocks(title="Autonote") as demo:
        gr.Markdown(
            "# Autonote\n"
            "Record piano audio or upload an existing recording, choose your musical "
            "settings, and click **Transcribe**."
        )

        audio_input = gr.Audio(
            label="Piano Audio (Record or Upload)",
            sources=["microphone", "upload"],
            type="filepath",
        )

        with gr.Row():
            key_signature_input = gr.Dropdown(
                label="Key Signature",
                choices=KEY_SIGNATURES,
                value=DEFAULT_KEY_SIGNATURE,
            )
            time_signature_input = gr.Dropdown(
                label="Time Signature",
                choices=TIME_SIGNATURES,
                value=DEFAULT_TIME_SIGNATURE,
            )
            bpm_input = gr.Number(
                label="Tempo (BPM)",
                value=DEFAULT_BPM,
                minimum=MIN_BPM,
                maximum=MAX_BPM,
                step=1,
                precision=0,
            )

        transcribe_button = gr.Button("Transcribe", variant="primary")
        status_output = gr.Textbox(
            label="Status",
            interactive=False,
            placeholder="Record or upload audio, adjust settings, and click Transcribe.",
        )
        notes_table = gr.Dataframe(
            label="Detected Notes",
            headers=NOTE_TABLE_HEADERS,
            datatype=["number", "str", "number", "number", "number"],
            interactive=False,
        )
        midi_download = gr.File(
            label="Generated MIDI",
            interactive=False,
        )
        musicxml_download = gr.File(
            label="Generated MusicXML",
            interactive=False,
        )

        transcribe_button.click(
            fn=handle_transcribe,
            inputs=[
                audio_input,
                key_signature_input,
                time_signature_input,
                bpm_input,
            ],
            outputs=[status_output, notes_table, midi_download, musicxml_download],
        )

    return demo
