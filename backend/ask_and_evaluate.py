import os
import json
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
import argparse

# ... (rest of imports)

# Load environment and configure client
load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')
if not API_KEY:
    print('Error: GEMINI_API_KEY not found in .env')
    exit(1)
genai.configure(api_key=API_KEY)

MODEL_NAME = 'gemini-2.5-flash'
QUESTIONS_FILE = Path('interview_questions.txt')
OUTPUT_FILE = Path('evaluated_questions.txt')

# ... (speech flags)

# ... (speak, listen functions - no change)

# ... (read_all_questions - no change)


def evaluate_answer(question, answer, qid=1):
    prompt = f'''
You are a Strict, Critical Senior Technical Interviewer. Your goal is to find gaps, vagueness, or lack of depth in the candidate's answer.
Evaluate the following candidate ANSWER to the provided interview QUESTION. 

CRITICAL INSTRUCTION:
- Be TOUGH. Do not be easily impressed.
- If the answer is vague, general, or lacks numbers/specifics, CRITICIZE it.
- Your "feedback" should be direct and point out the weakness immediately.
- Only give "Strong" if the answer is truly exceptional and specific.

Return ONLY valid JSON (no extra commentary) with these fields:
- id: integer
- question: the original question string
- answer_summary: one-sentence summary of the answer (<= 30 words)
- correctness: integer 1-10 (technical correctness and completeness)
- specificity: integer 1-10 (how specifically the answer cites technical actions, numbers, or artifacts)
- ownership: integer 1-10 (evidence the candidate personally implemented the work)
- clarity: integer 1-10 (clarity and conciseness)
- time_check: integer seconds (approx time required to say this answer aloud)
- overall: string one of ["Strong", "Acceptable", "Weak"]
- suggestion: a single short sentence (<= 30 words) describing the most important improvement.
- feedback: a conversational, 1-2 sentence CRITICAL reaction to the answer (e.g., "That answer was too generic; you didn't mention a single specific technology or metric.").


QUESTION:
"""{question}"""

ANSWER:
"""{answer}"""

Return only a single-line JSON object.
'''
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        try:
            resp = model.generate_content(prompt)
            raw = resp.text
        except Exception as api_error:
            print(f"API Error (evaluating answer, using mock): {api_error}")
            # Mock evaluation for offline mode (Smart Mock)
            # Simple heuristic: meaningful length = better score
            if len(answer) > 150:
                return {
                    "id": qid,
                    "question": question,
                    "answer_summary": "Candidate provided a detailed response.",
                    "correctness": 9,
                    "specificity": 8,
                    "ownership": 9,
                    "clarity": 9,
                    "time_check": 45,
                    "overall": "Strong",
                    "suggestion": "Great detail. Continue to quantify your impact.",
                    "feedback": "That was a much better answer. You clearly articulated your role and the specific technologies used. Good job."
                }, "Mock evaluation triggered due to API error (Strong Mock)."
            elif len(answer) > 50:
                 return {
                    "id": qid,
                    "question": question,
                    "answer_summary": "Candidate provided a brief response.",
                    "correctness": 7,
                    "specificity": 5,
                    "ownership": 6,
                    "clarity": 8,
                    "time_check": 20,
                    "overall": "Acceptable",
                    "suggestion": "Try to include more specific examples or metrics.",
                    "feedback": "This is an acceptable start, but it lacks depth. Can you give me a concrete example of a challenge you faced?"
                }, "Mock evaluation triggered due to API error (Acceptable Mock)."
            else:
                return {
                    "id": qid,
                    "question": question,
                    "answer_summary": "Candidate provided a generic response.",
                    "correctness": 5,
                    "specificity": 3,
                    "ownership": 4,
                    "clarity": 6,
                    "time_check": 10,
                    "overall": "Weak",
                    "suggestion": "You need to cite specific metrics and technologies.",
                    "feedback": "This answer is far too vague/short. You didn't explain YOUR specific contribution or the outcome."
                }, "Mock evaluation triggered due to API error (Weak Mock)."

        start = raw.find('{')
        end = raw.rfind('}')
        if start != -1 and end != -1 and end > start:
            json_str = raw[start:end+1]
            try:
                data = json.loads(json_str)
                return data, raw
            except Exception:
                return {"id": qid, "question": question, "error": "could not parse JSON"}, raw
        else:
            return {"id": qid, "question": question, "error": "no json returned"}, raw
    except Exception as e:
        return {"id": qid, "question": question, "error": str(e)}, ''


def generate_followup_question(original_question, answer, evaluation):
    """Generate a targeted follow-up question based on the evaluation."""
    weakness = evaluation.get('suggestion', 'Provide more technical depth')
    overall = evaluation.get('overall', 'Acceptable')
    
    # If overall is Strong, don't generate follow-up, return None
    if overall == 'Strong':
        return None
    
    prompt = f'''
You are an expert hiring interviewer. The candidate answered a question but showed a weakness. 
Generate ONE focused follow-up question that directly addresses the weakness and forces the candidate to provide more concrete technical details, ownership claims, or specific numbers.

ORIGINAL QUESTION:
"""{original_question}"""

CANDIDATE'S ANSWER:
"""{answer}"""

IDENTIFIED WEAKNESS:
{weakness}

Generate ONLY the follow-up question (no JSON, no extra text). End with a question mark.
Make it specific, 1-2 sentences, and impossible to answer vaguely.
'''
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        try:
            resp = model.generate_content(prompt)
            followup = resp.text.strip()
        except Exception as api_error:
            print(f"API Error (generating follow-up, using mock): {api_error}")
            return "Can you elaborate on your specific role in that project?"

        if not followup.endswith('?'):
            followup += '?'
        return followup
    except Exception as e:
        print(f'Error generating follow-up: {e}')
        return None


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Ask interview questions with optional STT/TTS')
    parser.add_argument('--stt', action='store_true', help='Enable speech-to-text (microphone). Requires speech_recognition and PyAudio.')
    parser.add_argument('--tts', action='store_true', help='Enable text-to-speech (speaks questions). Requires pyttsx3.')
    args = parser.parse_args()

    # Configure speech flags
    USE_STT = False
    USE_TTS = False
    if args.stt:
        if STT_MODULE_AVAILABLE:
            USE_STT = True
        else:
            print('STT requested but speech_recognition or microphone not available; falling back to typed input.')
    if args.tts:
        if TTS_MODULE_AVAILABLE:
            USE_TTS = True
        else:
            print('TTS requested but pyttsx3 not available; falling back to printed text.')

    questions = read_all_questions()
    if not questions:
        print('No questions found. Please create `interview_questions.txt` first.')
        exit(1)

    question_idx = 0

    while question_idx < len(questions):
        q = questions[question_idx]

        print(f'\n{"="*60}')
        print(f'QUESTION {question_idx + 1}/{len(questions)}')
        print(f'{"="*60}')
        print(f'\n{q}')
        print('\nType your answer. Finish with an empty line (press Enter twice).')

        # Read multiline input until blank line
        lines = []
        try:
            while True:
                line = input()
                if line.strip() == '':
                    break
                lines.append(line)
        except EOFError:
            pass

        answer = '\n'.join(lines).strip()
        if not answer:
            print('No answer entered. Skipping to next question.')
            question_idx += 1
            continue

        print('\nEvaluating your answer...')
        parsed, raw = evaluate_answer(q, answer, qid=question_idx + 1)

        entry = {
            "question_index": question_idx + 1,
            "mode": "ask_and_evaluate",
            "question": q,
            "answer": answer,
            "parsed": parsed,
            "raw": raw
        }
        with OUTPUT_FILE.open('a', encoding='utf-8') as out:
            out.write(json.dumps(entry, ensure_ascii=False) + '\n')

        print('\nEvaluation result:')
        print(json.dumps(parsed, ensure_ascii=False, indent=2))

        # Try to generate a follow-up question if the answer was weak/acceptable
        followup = generate_followup_question(q, answer, parsed)
        if followup:
            print(f'\nFollow-up question detected (weakness: {parsed.get("suggestion", "N/A")})')
            print(f'\n{followup}')
            print('\nType your answer to the follow-up. Finish with an empty line.')

            lines = []
            try:
                while True:
                    line = input()
                    if line.strip() == '':
                        break
                    lines.append(line)
            except EOFError:
                pass

            followup_answer = '\n'.join(lines).strip()
            if followup_answer:
                print('\nEvaluating your follow-up answer...')
                followup_parsed, followup_raw = evaluate_answer(followup, followup_answer, qid=question_idx + 1)

                followup_entry = {
                    "question_index": question_idx + 1,
                    "mode": "followup",
                    "original_question": q,
                    "followup_question": followup,
                    "answer": followup_answer,
                    "parsed": followup_parsed,
                    "raw": followup_raw
                }
                with OUTPUT_FILE.open('a', encoding='utf-8') as out:
                    out.write(json.dumps(followup_entry, ensure_ascii=False) + '\n')

                print('\nFollow-up Evaluation result:')
                print(json.dumps(followup_parsed, ensure_ascii=False, indent=2))

        print(f'\nResults appended to {OUTPUT_FILE}')
        question_idx += 1
        
        # Pause before next question
        if question_idx < len(questions):
            print(f'\n{"="*60}')
            input(f'Press Enter to continue to Question {question_idx + 1}...')

    print(f'\n{"="*60}')
    print('All questions answered! Interview complete!')
    print(f'{"="*60}')
