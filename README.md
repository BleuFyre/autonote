# AutoNote

**An AI-assisted piano audio-to-sheet-music transcription application.**

AutoNote converts recorded piano performances into musical notation. Users provide basic musical information, record or upload a piano performance, and receive a MIDI transcription and a MusicXML score that can be opened in notation software such as MuseScore.

## Overview

Transcribing a piano performance into sheet music involves more than identifying which notes were played. The system must also interpret their durations, organize them into measures, and represent them using appropriate musical notation.

AutoNote explores how audio recognition can be combined with music-theory-informed processing to produce readable sheet music from piano recordings.

The application currently focuses on **monophonic melodies**, with one note sounding at a time.

## Features

- Record piano audio directly through the application or upload an existing recording.
- Specify the intended key signature and time signature.
- Specify the performance tempo in beats per minute (BPM).
- Detect note pitches and their approximate onset and offset times.
- Generate a MIDI file containing detected notes.
- Convert detected notes into a Music21 score.
- Export the resulting score as MusicXML for use in notation software.

## How It Works

AutoNote uses the following processing pipeline:

`Audio → Basic Pitch → Rhythmic Interpretation → Music21 → MusicXML`

1. **Audio input:** The user records or uploads a piano performance.
2. **Audio transcription:** Spotify's Basic Pitch model analyzes the recording and identifies note events, including pitch, onset, offset, and confidence.
3. **Rhythmic interpretation:** AutoNote uses the supplied tempo to estimate note durations and quantize note onsets to a rhythmic grid.
4. **Score construction:** Music21 converts the detected notes into a musical score using the user's selected key signature, time signature, and tempo.
5. **MusicXML export:** The generated score is exported as MusicXML, which can be opened in applications such as MuseScore.

## Technologies

- **Python 3.11:** Main programming language.
- **Gradio:** Web-based user interface.
- **Spotify Basic Pitch:** Audio-to-MIDI transcription and note detection.
- **Music21:** Musical score construction and MusicXML generation.
- **MuseScore:** External notation software for viewing and evaluating generated scores.

## Installation

### Prerequisites

- Python 3.11
- Git

### Setup

Clone the repository:

```bash
git clone https://github.com/BleuFyre/autonote.git
cd autonote
```

Create and activate a virtual environment:

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Launch the application:

```bash
python app.py
```

Open the local URL displayed in the terminal (typically `http://127.0.0.1:7860`).

1. Record a piano performance or upload an audio recording.
2. Select the intended key signature.
3. Select the intended time signature.
4. Enter the performance tempo in BPM.
5. Click **Transcribe**.
6. Review the detected notes and download the generated MIDI and MusicXML files.
7. Open the MusicXML file in notation software such as MuseScore.

## Testing and Evaluation

AutoNote includes automated unit tests covering:

- Gradio interface construction and input validation.
- Audio transcription result handling.
- MIDI pitch-to-note-name conversion.
- Rhythmic duration estimation and onset quantization.
- Musical score construction and metadata.
- MusicXML export and parsing.

Run the tests with:

```bash
pip install pytest
pytest
```

In addition to automated tests, the application was evaluated using five short piano recordings designed to investigate different musical and rhythmic concepts, including:

- Basic quarter-note melodies.
- Quarter and eighth notes in different time signatures.
- Melodies containing rests.
- Triplet rhythms.
- Accidentals and sixteenth-note swing.

These recordings were used to examine the accuracy of pitch detection and the ability of the notation pipeline to represent different rhythmic patterns.

## Current Limitations

AutoNote is a prototype, and its transcription capabilities are still under development.

Current limitations include:

- **Monophonic input:** The application is designed for single-note melodies rather than simultaneous notes, chords, or independent piano hands.
- **User-supplied musical settings:** Key signature, time signature, and tempo must be provided by the user.
- **Limited rhythmic interpretation:** The current implementation supports quarter-note and eighth-note grid positions, with duration estimates based on half-beat increments. More complex rhythmic patterns require further development.
- **Audio recognition errors:** Basic Pitch may occasionally produce false detections, miss notes, or estimate note boundaries inaccurately.
- **Expressive performances:** Rubato, overlapping piano tones, and other performance variations can make rhythmic interpretation less reliable.

## Future Development

Potential improvements include:

- More sophisticated rhythmic interpretation.
- Recognition of rests, triplets, and sixteenth-note rhythms.
- Improved handling of overlapping note detections.
- Better pitch-detection accuracy and false-positive filtering.
- Support for polyphonic piano performances and multiple staves.
- More extensive evaluation using a wider variety of piano recordings.

## Project

AutoNote was developed as an academic project exploring the combination of AI-assisted audio transcription and music-theory-informed notation processing.
