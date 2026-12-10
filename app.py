"""Entry point for the Autonote Gradio application."""

from autonote.ui import build_ui


def main() -> None:
    """Build and launch the Gradio UI."""
    demo = build_ui()
    demo.launch()


if __name__ == "__main__":
    main()
