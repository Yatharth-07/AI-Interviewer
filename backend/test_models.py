import os
import google.genai as genai
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

models_to_test = [
    "gemini-1.5-flash",
    "models/gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash-001",
    "gemini-pro",
    "gemini-1.0-pro"
]

print("Testing models...")
for model_name in models_to_test:
    print(f"Testing {model_name}...", end="")
    try:
        response = client.models.generate_content(
            model=model_name,
            contents="Hello, suggest 1 interview question."
        )
        if response.text:
            print(" SUCCESS!")
            print(f"Example output: {response.text[:50]}...")
            break
    except Exception as e:
        print(f" FAILED.")
        # print(f"Error: {e}") # keep concise
