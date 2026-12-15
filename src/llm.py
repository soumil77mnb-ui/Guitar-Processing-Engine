import os
from dotenv import load_dotenv
from google import genai

# Read GEMINI_API_KEY from the .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


def ask_llm(prompt):
    # Every LLM call in the project goes through this one function,
    # so switching to another model later means changing only this file.
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text