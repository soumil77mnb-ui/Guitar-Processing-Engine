import os
from dotenv import load_dotenv
from google import genai
import time

# Read GEMINI_API_KEY from the .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


def ask_llm(prompt):
    # Every LLM call in the project goes through this one function,
    # so switching to another model later means changing only this file.
    # If the server is busy, wait and try again a few times.
    for attempt in range(1, 4):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config={"temperature": 0.2},
            )
            return response.text
        except Exception as error:
            print("LLM call failed (attempt", attempt, "of 3):", error)
            time.sleep(10 * attempt)   # wait 10s, then 20s, then 30s

    # All attempts failed: return empty text so the loop skips this round
    return ""