
import os
import json
import re
import uuid
import requests
from datetime import datetime
from dotenv import load_dotenv
from jsonschema import validate, ValidationError
import firebase_admin
from firebase_admin import credentials, firestore

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SHEETDB_API_URL = os.getenv("SHEETDB_API_URL")
FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH")

MODEL_NAME = "openai/gpt-4o"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_REPAIR_ATTEMPTS = 2
AUDIT_COLLECTION = "day15_audit_logs"

RESUME_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": ["string", "null"]},
        "email": {"type": ["string", "null"]},
        "phone": {"type": ["string", "null"]},
        "pan": {"type": ["string", "null"]},
        "dob": {"type": ["string", "null"]},
    },
    "required": ["name", "email", "phone", "pan", "dob"],
    "additionalProperties": False,
}


def initialize_firebase():
    if not FIREBASE_CREDENTIALS_PATH:
        raise RuntimeError("FIREBASE_CREDENTIALS_PATH is missing.")

    if not os.path.isfile(FIREBASE_CREDENTIALS_PATH):
        raise RuntimeError("Firebase credential file was not found.")

    try:
        app = firebase_admin.get_app()
    except ValueError:
        cert = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
        app = firebase_admin.initialize_app(cert)

    return firestore.client(app=app)


def validate_resume_data(data):
    try:
        validate(instance=data, schema=RESUME_SCHEMA)
    except ValidationError as exc:
        raise ValueError(
            f"Schema validation failed: {exc.message}"
        ) from exc

    pan = data["pan"]
    if pan is not None:
        if not isinstance(pan, str) or not re.fullmatch(
            r"[A-Z]{5}[0-9]{4}[A-Z]", pan
        ):
            raise ValueError("Invalid PAN format.")

    dob = data["dob"]
    if dob is not None:
        if not isinstance(dob, str):
            raise ValueError("DOB must be a string or null.")

        try:
            parsed = datetime.strptime(dob, "%d/%m/%Y")
            if parsed.strftime("%d/%m/%Y") != dob:
                raise ValueError("Incorrect DOB format.")
            if parsed.date() > datetime.today().date():
                raise ValueError("DOB cannot be in the future.")
        except ValueError as exc:
            raise ValueError(
                "Invalid DOB: use a real date in DD/MM/YYYY format."
            ) from exc

    return True


def call_openrouter(messages):
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is missing.")

    response = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "temperature": 0,
            "max_tokens": 500,
        },
        timeout=60,
    )

    if not response.ok:
        try:
            error = response.json().get("error", {})
            message = (
                error.get("message", "Request failed")
                if isinstance(error, dict)
                else "Request failed"
            )
        except ValueError:
            message = "Non-JSON error response"

        print(f"OpenRouter HTTP status: {response.status_code}")
        print(f"OpenRouter message: {str(message)[:250]}")
        response.raise_for_status()

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid OpenRouter response.") from exc

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Model returned empty content.")

    return content


def extract_and_validate_with_repair(
    content, resume_text, attempts_left=MAX_REPAIR_ATTEMPTS
):
    try:
        candidate = json.loads(content)
        validate_resume_data(candidate)
        return candidate

    except (json.JSONDecodeError, ValueError) as exc:
        if attempts_left <= 0:
            raise ValueError(
                "Invalid model output after repair attempts."
            ) from exc

        attempt = MAX_REPAIR_ATTEMPTS - attempts_left + 1
        print(f"Requesting repair ({attempt}/{MAX_REPAIR_ATTEMPTS})...")

        repaired = call_openrouter([
            {
                "role": "system",
                "content": "Repair resume data and return valid JSON only.",
            },
            {
                "role": "user",
                "content": f"""
Validation error: {str(exc)[:300]}
Required schema: {json.dumps(RESUME_SCHEMA)}

Return all five keys. Use null for missing values.
PAN must match five uppercase letters, four digits, one letter.
DOB must be a real DD/MM/YYYY date and not in the future.
Do not invent information. Return JSON only.

Original resume:
{resume_text}

Previous response:
{content}
""",
            },
        ])

        return extract_and_validate_with_repair(
            repaired, resume_text, attempts_left - 1
        )


def extract_resume_data(resume_text):
    content = call_openrouter([
        {
            "role": "system",
            "content": "Extract resume data and return valid JSON only.",
        },
        {
            "role": "user",
            "content": f"""
Extract name, email, phone, pan, and dob.
Include all five keys. Use null for missing values.
Do not invent information. DOB must use DD/MM/YYYY.
Return JSON only.

Resume:
{resume_text}
""",
        },
    ])

    return extract_and_validate_with_repair(content, resume_text)


def push_to_sheetdb(candidate):
    if not SHEETDB_API_URL:
        raise RuntimeError("SHEETDB_API_URL is missing.")

    response = requests.post(
        SHEETDB_API_URL,
        json={"data": [candidate]},
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    response.raise_for_status()
    return response.status_code


def write_audit_log(db, transaction_id, status, error_type=None,
                    http_status=None):
    record = {
        "transaction_id": transaction_id,
        "status": status,
        "error_type": error_type,
        "sheetdb_http_status": http_status,
        "model": MODEL_NAME,
        "timestamp": firestore.SERVER_TIMESTAMP,
    }

    db.collection(AUDIT_COLLECTION).document(transaction_id).set(record)


def process_candidate(candidate, db, sheetdb_writer=None):
    """Validate, submit, and audit. Writer injection supports safe tests."""

    transaction_id = str(uuid.uuid4())
    writer = sheetdb_writer or push_to_sheetdb
    status = "fail"
    error_type = None
    http_status = None
    result = None

    try:
        validate_resume_data(candidate)
        http_status = writer(candidate)
        status = "pass"
        result = {
            "transaction_id": transaction_id,
            "status": status,
        }

    except (ValueError, RuntimeError, requests.RequestException) as exc:
        error_type = type(exc).__name__
        result = {
            "transaction_id": transaction_id,
            "status": "fail",
            "error_type": error_type,
        }

    finally:
        try:
            write_audit_log(
                db, transaction_id, status, error_type, http_status
            )
            print(f"Firebase audit logged: {status}")
        except Exception as exc:
            print(
                "CRITICAL: Firebase audit failed "
                f"({type(exc).__name__})."
            )
            if result is not None:
                result["audit_log_status"] = "failed"

    return result


def run_validation_tests():
    valid = {
        "name": "Alex Kumar",
        "email": "alex@example.com",
        "phone": "9876543210",
        "pan": "ABCDE1234F",
        "dob": "15/08/1998",
    }

    validate_resume_data(valid)
    print("PASS: Valid data accepted.")

    cases = [
        ("Missing email", {k: v for k, v in valid.items() if k != "email"}),
        ("Invalid PAN", {**valid, "pan": "BADPAN"}),
        ("Impossible DOB", {**valid, "dob": "31/02/1998"}),
        ("Future DOB", {**valid, "dob": "01/01/2099"}),
    ]

    for label, data in cases:
        try:
            validate_resume_data(data)
            print(f"FAIL: {label} was accepted.")
        except ValueError:
            print(f"PASS: {label} rejected.")


def run_failure_handling_tests():
    """Test failures locally without sending data to SheetDB."""

    print("\nTesting malformed JSON repair limit...")

    def fake_model_response(messages):
        return "{this is not valid JSON"

    # Verify malformed output eventually fails instead of looping forever.
    original_call = globals()["call_openrouter"]
    globals()["call_openrouter"] = fake_model_response

    try:
        try:
            extract_and_validate_with_repair(
                "{malformed",
                "Fictional test resume",
                attempts_left=2,
            )
            print("FAIL: Malformed output was accepted.")
        except ValueError:
            print("PASS: Malformed output stopped after repair attempts.")
    finally:
        globals()["call_openrouter"] = original_call

    print("\nTesting failed SheetDB transaction...")
    valid = {
        "name": "Test Candidate",
        "email": "test@example.com",
        "phone": "9876543210",
        "pan": "ABCDE1234F",
        "dob": "15/08/1998",
    }

    class FakeAuditCollection:
        def __init__(self):
            self.record = None

        def document(self, transaction_id):
            collection = self

            class FakeDocument:
                def set(self, record):
                    collection.record = record

            return FakeDocument()

    class FakeDB:
        def __init__(self):
            self.collection_data = FakeAuditCollection()

        def collection(self, name):
            return self.collection_data

    fake_db = FakeDB()

    def fake_failed_sheetdb(candidate):
        raise requests.HTTPError("Simulated SheetDB failure")

    result = process_candidate(
        valid,
        fake_db,
        sheetdb_writer=fake_failed_sheetdb,
    )

    if (
        result["status"] == "fail"
        and fake_db.collection_data.record is not None
        and fake_db.collection_data.record["status"] == "fail"
    ):
        print("PASS: SheetDB failure produced a failed audit record.")
    else:
        print("FAIL: Failed transaction audit test did not pass.")


if __name__ == "__main__":
    run_validation_tests()
    run_failure_handling_tests()

    print("\nLocal tests completed.")
    print("No live OpenRouter or SheetDB request was made by these tests.")
