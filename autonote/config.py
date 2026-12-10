"""Configuration constants and default UI options for Autonote."""

KEY_SIGNATURES: list[str] = [
    "C Major",
    "G Major",
    "D Major",
    "A Major",
    "E Major",
    "B Major",
    "F# Major",
    "F Major",
    "Bb Major",
    "Eb Major",
    "Ab Major",
    "Db Major",
    "A Minor",
    "E Minor",
    "B Minor",
    "F# Minor",
    "C# Minor",
    "G# Minor",
    "D Minor",
    "G Minor",
    "C Minor",
    "F Minor",
    "Bb Minor",
    "Eb Minor",
]

TIME_SIGNATURES: list[str] = [
    "4/4",
    "3/4",
    "2/4",
    "6/8",
    "3/8",
    "9/8",
    "12/8",
    "2/2",
]

DEFAULT_KEY_SIGNATURE = "C Major"
DEFAULT_TIME_SIGNATURE = "4/4"
DEFAULT_BPM = 120
MIN_BPM = 20
MAX_BPM = 300
