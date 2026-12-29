import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

sample_resume = """
Rahul Kumar
Contact: +91 9123456789 | rahul.kumar@example.com

Preferred Location:
Hyderabad, Telangana

Experience:
GenAI Engineer with 2 years of experience in developing AI-powered applications.
Worked on LLM  integrations, prompt engineering, and REST API development.
Previously worked as a Software Engineer at TechNova Solutions.

Skills:
python, Java, Prompt Engineering, REST APIs, Git, SQL
"""

system_instruction = """
You are a strict candidate information extraction engine.

Your task is to extract the candidate's Full Name, Email, Primary Skills,
Experience, and Preferred Location from the provided resume text.

CRITICAL RULES:
1. Enclose the extracted information strictly inside <data> and </data> tags.
2. Do not include greetings, explanations, or conversational filler.
3. Do not add information that is not present in the resume.
4. Keep the extracted information clear and structured.

Required output format:

<data>
Full Name: ...
Email: ...
Primary Skills: ...
Experience: ...
Preferred Location: ...
</data>
"""


def extract_structured_payload(raw_text):

    try:
        response = client.chat.completions.create(
            model="openai/gpt-4o",
            max_tokens=500,
            messages=[
                {
                    "role": "system",
                    "content": system_instruction
                },
                {
                    "role": "user",
                    "content": raw_text
                }
            ]
        )

        response_text = response.choices[0].message.content

    except Exception as error:
        return f"API Error: {error}"

    start_tag = "<data>"
    end_tag = "</data>"

    start_index = response_text.find(start_tag)
    end_index = response_text.find(end_tag)

    if start_index == -1 or end_index == -1:
        return "Invalid response: <data> tags not found"

    start_index += len(start_tag)

    structured_data = response_text[start_index:end_index].strip()

    return structured_data


print("----- Structured Candidate Data -----")

result = extract_structured_payload(sample_resume)

print(result)