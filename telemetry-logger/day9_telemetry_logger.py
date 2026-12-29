import os
import time
import json
import logging

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

llm_client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("day9_audit.log"),
        logging.StreamHandler()
    ]
)


def send_prompt(prompt_text):
    response = llm_client.chat.completions.create(
        model="openai/gpt-4o",
        #model="invalid-test-model", #testing failure case
        max_tokens=100,
        messages=[
            {
                "role": "user",
                "content": prompt_text
            }
        ]
    )

    return response


def measure_request(prompt_text):
    started_at = time.perf_counter()

    try:
        response = send_prompt(prompt_text)
        finished_at = time.perf_counter()

        elapsed_time = round(finished_at - started_at, 3)

        return response, elapsed_time, None

    except Exception as error:
        finished_at = time.perf_counter()

        elapsed_time = round(finished_at - started_at, 3)

        return None, elapsed_time, error


def read_token_usage(response):
    usage = response.usage

    return {
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens
    }


def build_audit_record(elapsed_time, token_data):
    return {
        "status": "SUCCESS",
        "execution_time_seconds": elapsed_time,
        "token_usage": token_data
    }


def write_audit_log(audit_record):
    logging.info(
        "Audit Record: %s",
        json.dumps(audit_record)
    )


def create_failure_record(error, elapsed_time):
    return {
        "status": "FAILED",
        "execution_time_seconds": elapsed_time,
        "error": str(error)
    }


prompt = "Extract the name and role from this profile: Prasad D, Gen AI Specialist."


try:
    response, elapsed_time, error = measure_request(prompt)

    if error is not None:

        failure_record = create_failure_record(
            error,
            elapsed_time
        )

        write_audit_log(failure_record)

        print("\n--- Execution Failed ---")
        print(json.dumps(failure_record, indent=2))

    else:

        token_data = read_token_usage(response)

        audit_record = build_audit_record(
            elapsed_time,
            token_data
        )

        write_audit_log(audit_record)

        print("\n--- LLM Response ---")
        print(response.choices[0].message.content)

        print("\n--- Telemetry ---")
        print(json.dumps(audit_record, indent=2))

except Exception as error:

    print("\n--- Unexpected Error ---")
    print(str(error))