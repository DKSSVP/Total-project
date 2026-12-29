
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from groq import APIConnectionError, APIStatusError, RateLimitError


# Load environment variables from .env
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

SUPPORTED_FORMATS = {
    ".wav", ".mp3", ".mp4", ".mpeg",
    ".mpga", ".m4a", ".ogg", ".webm", ".flac"
}

MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB
DEFAULT_LOGPROB_THRESHOLD = -1.0


def initialize_client():
    """Initialize the Groq API client."""
    if not API_KEY:
        print("[ERROR] GROQ_API_KEY was not found.")
        print("Check your .env file.")
        return None

    return Groq(api_key=API_KEY)


def validate_audio_file(file_path):
    """Validate the audio file before processing."""
    path = Path(file_path).expanduser()

    if not path.exists():
        print(f"[ERROR] File not found: {path}")
        return None

    if not path.is_file():
        print("[ERROR] The supplied path is not a file.")
        return None

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        print("[ERROR] Unsupported audio format.")
        print("Supported formats: WAV, MP3, MP4, M4A, OGG, WEBM, FLAC.")
        return None

    if path.stat().st_size == 0:
        print("[ERROR] The audio file is empty.")
        return None

    if path.stat().st_size > MAX_FILE_SIZE:
        print("[ERROR] Audio file exceeds the 25 MB size limit.")
        return None

    return path


def analyze_audio_logprobs(
    client,
    audio_file_path,
    logprob_threshold=DEFAULT_LOGPROB_THRESHOLD
):
    """
    Transcribe audio and flag segments whose avg_logprob
    falls below the configured threshold.
    """
    path = validate_audio_file(audio_file_path)

    if path is None:
        return None

    try:
        print("\n[PROCESSING] Sending audio to Groq Whisper API...")

        with path.open("rb") as audio:
            response = client.audio.transcriptions.create(
                file=(path.name, audio.read()),
                model="whisper-large-v3-turbo",
                response_format="verbose_json",
                timestamp_granularities=["segment"],
                temperature=0.0
            )

        print("\n[SUCCESS] Transcription completed.")
        print("\n--- TRANSCRIBED TEXT ---")
        print(response.text)

        anomalies = []
        segments = response.segments or []

        print("\n--- SEGMENT LOGPROB AUDIT ---")
        print(f"Threshold: {logprob_threshold:.2f}")

        for segment in segments:
            start = segment.get("start")
            end = segment.get("end")
            text = segment.get("text", "")
            avg_logprob = segment.get("avg_logprob")

            if start is None or end is None:
                print("[WARNING] Segment has no valid timestamps.")
                continue

            if avg_logprob is None:
                print(
                    f"[WARNING] No avg_logprob for segment "
                    f"{start:.1f}s - {end:.1f}s."
                )
                continue

            print(
                f"\n[{start:.1f}s - {end:.1f}s] "
                f"avg_logprob: {avg_logprob:.3f}"
            )
            print(f"Text: {text.strip()}")

            if avg_logprob < logprob_threshold:
                anomaly_info = {
                    "time_window": f"{start:.1f}s - {end:.1f}s",
                    "start": start,
                    "end": end,
                    "avg_logprob": avg_logprob,
                    "flagged_text": text.strip(),
                    "reason": "LOW_CONFIDENCE_OR_WHISPER_DETECTED"
                }

                anomalies.append(anomaly_info)

                print(
                    "[WARNING] ANOMALY DETECTED: "
                    "LOW_CONFIDENCE_OR_WHISPER_DETECTED"
                )
            else:
                print("[OK] Segment passed the threshold check.")

        result = {
            "audio_file": path.name,
            "model": "whisper-large-v3-turbo",
            "logprob_threshold": logprob_threshold,
            "transcription": response.text,
            "total_segments": len(segments),
            "flagged_segments": len(anomalies),
            "anomalies": anomalies
        }

        output_path = path.with_name(
            f"{path.stem}_anomaly_report.json"
        )

        with output_path.open("w", encoding="utf-8") as output_file:
            json.dump(
                result,
                output_file,
                indent=2,
                ensure_ascii=False
            )

        print("\n--- ANALYSIS SUMMARY ---")
        print(f"Total segments: {len(segments)}")
        print(f"Flagged segments: {len(anomalies)}")
        print(f"Report saved to: {output_path}")

        if not anomalies:
            print("[OK] No segments crossed the configured threshold.")

        return result

    except RateLimitError:
        print("[ERROR] Groq API rate limit reached.")
    except APIStatusError as error:
        print(f"[ERROR] Groq API returned HTTP {error.status_code}.")
        print(str(error))
    except APIConnectionError:
        print("[ERROR] Could not connect to Groq.")
        print("Check your internet connection.")
    except Exception as error:
        print(f"[ERROR] Unexpected error: {error}")

    return None


def main():
    """Run the interactive log probability analyzer."""
    print("Whisper Logprob Anomaly Capture Engine Initialized.")

    client = initialize_client()
    if client is None:
        return

    while True:
        file_path = input(
            "\nEnter an audio file path (or press Enter to exit): "
        ).strip().strip('"')

        if not file_path:
            print("Exiting Day 18 analyzer.")
            break

        threshold_input = input(
            f"Enter avg_logprob threshold "
            f"(press Enter for {DEFAULT_LOGPROB_THRESHOLD}): "
        ).strip()

        try:
            threshold = (
                float(threshold_input)
                if threshold_input
                else DEFAULT_LOGPROB_THRESHOLD
            )
        except ValueError:
            print("[ERROR] Threshold must be a valid number.")
            continue

        result = analyze_audio_logprobs(
            client,
            file_path,
            logprob_threshold=threshold
        )

        if result is not None:
            break


if __name__ == "__main__":
    main()
