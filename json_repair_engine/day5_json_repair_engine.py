import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

candidate_input = """
Candidate Name: Rahul Kumar
Email: rahul.kumar@example.com
Current Role: GenAI Engineer
Experience: 2 years
Skills: Python, Java, Prompt Engineering, REST APIs
Location: Hyderabad
"""

json_prompt = f"""
Convert the candidate information below into a valid JSON object.

Candidate Information:
{candidate_input}

Return JSON only.
Do not add explanations or Markdown.
"""

def generate_candidate_json(prompt):
    response = client.chat.completions.create(
        model="openai/gpt-4o",
        max_tokens=300,
        messages=[
            {
                "role": "system",
                "content": "You convert candidate information into JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()

def validate_json(raw_output):
    try:
        return json.loads(raw_output)

    except json.JSONDecodeError as error:
        print("Invalid JSON detected.")
        print("Error:", error)

        return repair_json_payload(
            raw_output,
            str(error)
        )

def repair_json_payload(malformed_output, error_message, attempt=1, max_attempts=3):

    if attempt > max_attempts:
        raise Exception("Maximum JSON repair attempts reached.")

    print(f"Repair attempt {attempt} started.")

    repair_prompt = f"""
You are a JSON repair assistant.

The following JSON failed validation.

JSON Error:
{error_message}

Malformed JSON:
{malformed_output}

Fix the JSON syntax.

Rules:
- Return only valid JSON.
- Do not add Markdown.
- Do not add explanations.
- Do not change the actual candidate information.
"""

    response = client.chat.completions.create(
        model="openai/gpt-4o",
        max_tokens=300,
        messages=[
            {
                "role": "system",
                "content": "You repair malformed JSON and return valid JSON only."
            },
            {
                "role": "user",
                "content": repair_prompt
            }
        ]
    )

    repaired_output = response.choices[0].message.content.strip()

    try:
        repaired_data = json.loads(repaired_output)
        print("JSON repaired successfully.")
        return repaired_data

    except json.JSONDecodeError as error:
        return repair_json_payload(
            repaired_output,
            str(error),
            attempt + 1,
            max_attempts
        )

raw_output = generate_candidate_json(json_prompt)

#raw_output = raw_output.replace("}", ",}", 1)

print("----- Raw LLM Output -----")
print(raw_output)

validated_data = validate_json(raw_output)

if validated_data is not None:
    print("----- Valid JSON -----")
    print(json.dumps(validated_data, indent=2))

"""
# maximum attempt test
print("----- Maximum Attempt Test -----")

try:
    repair_json_payload(
        '{"name":"Rahul Kumar",}',
        "Illegal trailing comma",
        attempt=4,
        max_attempts=3
    )

except Exception as error:
    print("Repair stopped:", error)
"""