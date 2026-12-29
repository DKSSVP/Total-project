import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


resume_1 = """
Rahul Kumar
Contact: +91 9123456789 | rahul.kumar@example.com

Preferred Location:
Hyderabad, Telangana

Experience:
GenAI Engineer with 2 years of experience in developing AI-powered applications.
Worked on LLM integrations, prompt engineering, and REST API development.
Previously worked as a Software Engineer at TechNova Solutions.

Skills:
Python, Java, Prompt Engineering, REST APIs, Git, SQL
"""


resume_2 = """
Preeti Shetty
Contact: +91 9876543210 | preeti.shetty@example.com

Preferred Location:
Bangalore, Karnataka

Experience:
AI Engineer with 3 years of experience in machine learning and cloud applications.

Skills:
Python, AWS, Machine Learning, Docker, SQL
"""


resume_3 = """
Arjun Reddy
Contact: +91 9123456780 | arjun.reddy@example.com

Preferred Location:
Chennai, Tamil Nadu

Experience:
Software Engineer with 4 years of experience in backend development.

Skills:
Java, Spring Boot, REST APIs, SQL, Git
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


# Store all resumes
resumes = [resume_1, resume_2, resume_3]


# Process each resume one by one
for index, resume in enumerate(resumes, start=1):

    print(f"\n----- Candidate {index} -----")

    result = extract_structured_payload(resume)

    print(result)