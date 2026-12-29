import os
import difflib
from datetime import datetime

import sounddevice as sd
import soundfile as sf

from dotenv import load_dotenv
from groq import Groq


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

AUDIO_FILE = os.path.join(
    PROJECT_DIR,
    "day20_pronunciation_audio.wav"
)

RESULT_FILE = os.path.join(
    PROJECT_DIR,
    "test_result.txt"
)

SAMPLE_RATE = 16000
RECORD_SECONDS = 15

REFERENCE_TEXT = """
Artificial intelligence is transforming the way people learn,
communicate, and work. Practicing speaking every day helps
improve confidence, pronunciation, and communication skills.
"""


# --------------------------------------------------
# INITIALIZE GROQ
# --------------------------------------------------

load_dotenv(
    os.path.join(PROJECT_DIR, ".env")
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "Groq API key not found. "
        "Please configure GROQ_API_KEY in the .env file."
    )

client = Groq(
    api_key=GROQ_API_KEY
)


# --------------------------------------------------
# RECORD AUDIO
# --------------------------------------------------

def record_audio():

    print("\n" + "=" * 50)
    print("DAY 20 - PRONUNCIATION ASSESSMENT")
    print("=" * 50)

    print("\nReference Text:")
    print(REFERENCE_TEXT)

    print("\nRecording will start in 3 seconds...")
    print("Please read the reference text clearly.")

    import time
    time.sleep(3)

    print("\nRecording started...")

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    print("Recording completed.")

    sf.write(
        AUDIO_FILE,
        audio,
        SAMPLE_RATE
    )

    print("\nAudio saved permanently:")
    print(AUDIO_FILE)

    return AUDIO_FILE


# --------------------------------------------------
# TRANSCRIBE AUDIO
# --------------------------------------------------

def transcribe_audio(audio_file):

    print("\nTranscribing audio using Groq Whisper...")

    with open(audio_file, "rb") as audio:

        transcription = client.audio.transcriptions.create(
            file=audio,
            model="whisper-large-v3-turbo",
            response_format="text",
            language="en"
        )

    recognized_text = str(transcription).strip()

    print("\nRecognized Text:")
    print(recognized_text)

    return recognized_text


# --------------------------------------------------
# TEXT SIMILARITY
# --------------------------------------------------

def calculate_similarity(reference_text, recognized_text):

    reference_words = reference_text.lower().split()

    recognized_words = recognized_text.lower().split()

    similarity = difflib.SequenceMatcher(
        None,
        reference_words,
        recognized_words
    ).ratio()

    similarity_percentage = similarity * 100

    return similarity_percentage


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

def save_results(
    reference_text,
    recognized_text,
    similarity_percentage,
    status
):

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    result_content = f"""
DAY 20 - PRONUNCIATION ASSESSMENT
==================================

Date and Time:
{current_time}

Reference Text:
{reference_text.strip()}

Recognized Text:
{recognized_text}

Text Similarity:
{similarity_percentage:.2f}%

Audio File:
{AUDIO_FILE}

Status:
{status}

Assessment Method:
Groq Whisper transcription and text similarity.

Note:
Text similarity compares recognized words with the reference text.
It is not an Azure pronunciation assessment score.
It does not measure individual pronunciation,
articulation, prosody, or multidimensional fluency.

==================================
"""

    with open(
        RESULT_FILE,
        "a",
        encoding="utf-8"
    ) as result_file:

        result_file.write(result_content)

    print("\nResults saved to:")
    print(RESULT_FILE)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    try:

        audio_file = record_audio()

        recognized_text = transcribe_audio(
            audio_file
        )

        similarity_percentage = calculate_similarity(
            REFERENCE_TEXT,
            recognized_text
        )

        status = "COMPLETED"

        save_results(
            REFERENCE_TEXT,
            recognized_text,
            similarity_percentage,
            status
        )

        print("\n" + "=" * 50)
        print("ASSESSMENT RESULTS")
        print("=" * 50)

        print(
            f"\nText Similarity: "
            f"{similarity_percentage:.2f}%"
        )

        print("\nAudio recording:")
        print(AUDIO_FILE)

        print("\nTest results:")
        print(RESULT_FILE)

        print("\nDay 20 assessment completed successfully.")

    except Exception as error:

        print("\nAn error occurred:")
        print(error)

        with open(
            RESULT_FILE,
            "a",
            encoding="utf-8"
        ) as result_file:

            result_file.write(
                f"\nERROR - {datetime.now()}\n"
                f"{str(error)}\n"
            )


# --------------------------------------------------
# EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    main()