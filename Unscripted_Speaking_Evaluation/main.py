import os
import asyncio
import sounddevice as sd
import soundfile as sf

from dotenv import load_dotenv
from groq import Groq

# --------------------------------------------------
# Day 21: Unscripted Speaking Evaluation Pipeline
# --------------------------------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. Please configure it in your .env file."
    )

client = Groq(api_key=GROQ_API_KEY)

AUDIO_FILE = "day21_speaking_audio.wav"
RESULT_FILE = "test_result.txt"

SAMPLE_RATE = 16000
MAX_DURATION = 120

TOPICS = [
    "Describe your daily routine.",
    "Explain the importance of artificial intelligence.",
    "Talk about your favorite technology.",
    "Describe your career goals.",
    "Explain how technology helps students.",
]


# --------------------------------------------------
# Display topic prompt
# --------------------------------------------------

def display_topics():
    print("\n========================================")
    print(" DAY 21 - UNSCRIPTED SPEAKING EVALUATION")
    print("========================================")

    print("\nChoose a topic:")

    for index, topic in enumerate(TOPICS, start=1):
        print(f"{index}. {topic}")

    while True:
        try:
            choice = int(input("\nEnter topic number: "))

            if 1 <= choice <= len(TOPICS):
                return TOPICS[choice - 1]

            print("Please select a valid topic.")

        except ValueError:
            print("Please enter a number.")


# --------------------------------------------------
# Record microphone audio
# --------------------------------------------------

def record_audio():
    print("\nMaximum recording duration: 2 minutes.")
    input("Press ENTER when you are ready to start recording...")

    print("\nRecording started.")
    print("Speak naturally about the selected topic.")
    print("Recording will stop after 120 seconds.")

    audio = sd.rec(
        int(MAX_DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    print("\nRecording completed.")

    sf.write(
        AUDIO_FILE,
        audio,
        SAMPLE_RATE
    )

    print(f"Audio saved: {AUDIO_FILE}")

    return audio


# --------------------------------------------------
# Groq Whisper transcription
# --------------------------------------------------

async def transcribe_audio():

    print("\nSending audio to Groq Whisper...")

    def groq_transcription():

        with open(AUDIO_FILE, "rb") as audio_file:

            response = client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-large-v3",
                response_format="text"
            )

        return response

    transcription = await asyncio.to_thread(
        groq_transcription
    )

    if not isinstance(transcription, str):
        transcription = str(transcription)

    print("\nTranscription completed.")

    return transcription.strip()


# --------------------------------------------------
# Calculate basic speaking metrics
# --------------------------------------------------

def calculate_metrics(transcription, duration_seconds):

    words = transcription.split()

    word_count = len(words)

    duration_minutes = duration_seconds / 60

    if duration_minutes > 0:
        words_per_minute = word_count / duration_minutes
    else:
        words_per_minute = 0

    filler_words = [
        "um",
        "uh",
        "hmm",
        "like",
        "actually",
        "basically"
    ]

    transcription_lower = transcription.lower()

    filler_count = sum(
        transcription_lower.split().count(word)
        for word in filler_words
    )

    return {
        "word_count": word_count,
        "duration_seconds": duration_seconds,
        "words_per_minute": round(words_per_minute, 2),
        "filler_word_count": filler_count
    }


# --------------------------------------------------
# Save results
# --------------------------------------------------

def save_results(topic, transcription, metrics):

    with open(
        RESULT_FILE,
        "w",
        encoding="utf-8"
    ) as result_file:

        result_file.write(
            "DAY 21 - UNSCRIPTED SPEAKING EVALUATION\n"
        )

        result_file.write("=" * 45 + "\n\n")

        result_file.write(
            f"Topic: {topic}\n\n"
        )

        result_file.write(
            "TRANSCRIPTION\n"
        )

        result_file.write("-" * 30 + "\n")

        result_file.write(
            transcription + "\n\n"
        )

        result_file.write(
            "BASIC SPEAKING METRICS\n"
        )

        result_file.write("-" * 30 + "\n")

        result_file.write(
            f"Duration: {metrics['duration_seconds']:.2f} seconds\n"
        )

        result_file.write(
            f"Word Count: {metrics['word_count']}\n"
        )

        result_file.write(
            f"Words Per Minute: {metrics['words_per_minute']}\n"
        )

        result_file.write(
            f"Filler Word Count: {metrics['filler_word_count']}\n\n"
        )

        result_file.write(
            "EVALUATION LIMITATIONS\n"
        )

        result_file.write("-" * 30 + "\n")

        result_file.write(
            "Groq Whisper was used for speech transcription.\n"
        )

        result_file.write(
            "Words per minute and filler-word count are basic "
            "local metrics.\n"
        )

        result_file.write(
            "Actual Azure prosody, rhythm, and accuracy scores "
            "were not calculated.\n"
        )

    print(f"\nResults saved: {RESULT_FILE}")


# --------------------------------------------------
# Main asynchronous pipeline
# --------------------------------------------------

async def main():

    topic = display_topics()

    print("\nSelected topic:")
    print(topic)

    audio = record_audio()

    duration_seconds = len(audio) / SAMPLE_RATE

    transcription = await transcribe_audio()

    metrics = calculate_metrics(
        transcription,
        duration_seconds
    )

    save_results(
        topic,
        transcription,
        metrics
    )

    print("\n========================================")
    print(" EVALUATION RESULTS")
    print("========================================")

    print(f"\nTopic: {topic}")

    print("\nTranscription:")
    print(transcription)

    print("\nBasic Speaking Metrics:")

    print(
        f"Duration: {metrics['duration_seconds']:.2f} seconds"
    )

    print(
        f"Word Count: {metrics['word_count']}"
    )

    print(
        f"Words Per Minute: {metrics['words_per_minute']}"
    )

    print(
        f"Filler Words: {metrics['filler_word_count']}"
    )

    print("\nNote:")
    print(
        "These are basic speaking metrics, not Azure "
        "multidimensional fluency scores."
    )


# --------------------------------------------------
# Entry point
# --------------------------------------------------

if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

    except Exception as error:
        print(f"\nError: {error}")