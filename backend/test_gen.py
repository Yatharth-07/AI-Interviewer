from generate_interview_questions import generate_interview_questions
import os

# Mock a simple resume
resume_text = "Experienced Python Developer with 5 years of experience."

print("Testing generation...")
try:
    result = generate_interview_questions(resume_text)
    if result:
        print("Success!")
        print(result[:100])
    else:
        print("Failed (returned None)")
except Exception as e:
    print(f"Exception during test: {e}")
