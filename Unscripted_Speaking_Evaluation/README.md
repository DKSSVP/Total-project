# Day 21 – Unscripted Speaking Evaluation

## Objective
Build an unscripted speaking evaluation pipeline that captures microphone audio, converts speech into text, and evaluates speaking performance.

## Project Description
This project allows users to select a speaking topic, record their speech, and evaluate the recorded audio.

The application uses Groq Whisper for speech transcription and calculates basic speaking metrics.

## Features
- Select a speaking topic.
- Record microphone audio for up to 2 minutes.
- Save the recorded audio as a WAV file.
- Convert speech into text using Groq Whisper.
- Calculate total word count.
- Calculate speaking speed in words per minute (WPM).
- Count common filler words.
- Save evaluation results in `test_result.txt`.

## Technologies Used
- Python
- Groq API
- Groq Whisper (`whisper-large-v3`)
- SoundDevice
- SoundFile
- Python Dotenv
- Asyncio

## Project Files
- `main.py` – Main application code.
- `requirements.txt` – Python dependencies.
- `.env` – Environment variables and Groq API key.
- `.gitignore` – Files excluded from Git.
- `day21_speaking_audio.wav` – Recorded speaking audio.
- `test_result.txt` – Transcription and evaluation results.

## Workflow
1. Start the application.
2. Select a speaking topic.
3. Record audio using the microphone.
4. Save the recorded audio.
5. Send the audio to Groq Whisper for transcription.
6. Calculate word count, speaking speed, and filler words.
7. Save the transcription and evaluation results.

## Testing
The application was tested by recording speech on the topic:

**Explain how technology helps students.**

### Test Results
- Audio duration: 120 seconds
- Word count: 144
- Speaking speed: 72 WPM
- Filler word count: 0
- Speech transcription: Successful

The recorded audio and evaluation results are saved in the project folder.

## Current Limitations
- The current implementation uses a console-based interface.
- The current implementation uses Groq Whisper for transcription.
- Azure multidimensional pronunciation and fluency scores are not implemented.
- Prosody, rhythm, and accuracy scores are not currently extracted.

## Conclusion
The Day 21 application successfully records speaking audio, transcribes speech using Groq Whisper, calculates basic speaking metrics, and saves the evaluation results.

The current implementation provides basic unscripted speaking evaluation using Groq.