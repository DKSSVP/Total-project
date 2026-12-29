
# Day 20 - Pronunciation Assessment API Integration

## Objective
Develop a structured reading practice application that compares
spoken audio with predefined text.

## Technologies
- Python
- Groq API
- Whisper transcription
- SoundDevice
- SoundFile
- Python Dotenv

## Project Files
- main.py: Main application
- .env: Groq API key
- .gitignore: Git ignored files
- requirements.txt: Required Python packages
- README.md: Project documentation
- day20_pronunciation_audio.wav: Recorded audio
- test_result.txt: Application test results

## Features
1. Record voice using the microphone.
2. Save the recording as a WAV file.
3. Transcribe recorded audio using Groq Whisper.
4. Compare recognized text with predefined text.
5. Calculate text similarity percentage.
6. Save the test results.
7. Keep the recorded audio permanently.

## Installation

Install required packages:

    python -m pip install -r requirements.txt

## Configuration

Create a .env file in the project folder.

Add:

    GROQ_API_KEY=your_groq_api_key_here

Replace the placeholder with your actual API key.

## Run Application

    python main.py

## Output Files

The application should save these files in the same
folder as main.py:

    day20_pronunciation_audio.wav
    test_result.txt

## Assessment Note

This project uses Groq Whisper for speech transcription
and text similarity for comparison.

Text similarity measures how closely the recognized
words match the reference text.

It is not an Azure Speech Pronunciation Assessment
score and does not provide Azure's pronunciation,
accuracy, fluency, or prosody scoring.

## Day 20 Status

Complete the recording, transcription, result verification,
and Git commit before proceeding to Day 21.
