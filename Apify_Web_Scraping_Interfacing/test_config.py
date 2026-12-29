import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("CONTEXT_DEV_API_KEY")

if api_key:
    print("SUCCESS: Context.dev API key loaded.")
else:
    print("ERROR: Context.dev API key not found.")