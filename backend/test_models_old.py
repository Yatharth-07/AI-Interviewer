import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=API_KEY)

print("Listing models with google.generativeai...")
try:
    with open("models.log", "w") as f:
        for m in genai.list_models():
            f.write(f"name: {m.name}\n")
            f.write(f"supported_generation_methods: {m.supported_generation_methods}\n")
            print(f"Logged: {m.name}")
except Exception as e:
    with open("models.log", "w") as f:
        f.write(f"Error: {e}\n")
    print(f"Error: {e}")
