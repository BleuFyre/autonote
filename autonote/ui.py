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


def handle_transcribe_placeholder(
    audio_path: str | None,
    key_signature: str,
    time_signature: str,
    bpm: float | int | None,
) -> str:
    """Validate UI inputs and return a placeholder status message.

    Transcription is intentionally not implemented in this UI-only increment.
    """
    if not audio_path:
        return "Please record audio or upload an audio file before transcribing."

    path = Path(audio_path)
    if not path.is_file():
        return f"Audio file could not be found: {audio_path}"

    if bpm is None or not (MIN_BPM <= float(bpm) <= MAX_BPM):
        return f"Please enter a tempo between {MIN_BPM} and {MAX_BPM} BPM."

    return (
        f"Ready to transcribe '{path.name}' "
        f"(Key: {key_signature}, Time Signature: {time_signature}, Tempo: {int(bpm)} BPM). "
        "Transcription is not implemented yet."
    )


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

        transcribe_button.click(
            fn=handle_transcribe_placeholder,
            inputs=[
                audio_input,
                key_signature_input,
                time_signature_input,
                bpm_input,
            ],
            outputs=status_output,
        )

    return demo
