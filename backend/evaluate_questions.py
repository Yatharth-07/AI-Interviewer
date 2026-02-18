import os
from dotenv import load_dotenv
import google.genai as genai
import json
from pathlib import Path

# Load env
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    print("Error: GEMINI_API_KEY not found in .env file")
    exit(1)

client = genai.Client(api_key=API_KEY)

INPUT_FILE = Path("interview_questions.txt")
OUTPUT_FILE = Path("evaluated_questions.txt")
MODEL = "gemini-2.5-flash"


def read_questions(path):
    text = path.read_text(encoding='utf-8')
    # Split by commas, but ignore empty items
    parts = [p.strip() for p in text.split(',')]
    questions = [p for p in parts if p]
    return questions


def evaluate_question(q, qid):
    # Prompt asks model to return only JSON with fixed fields
    prompt = f'''
You are an expert hiring interviewer and evaluator. Evaluate the following interview question and return ONLY valid JSON (no extra commentary) with these fields:
- id: integer
- question: the original question string
- specificity: integer 1-10 (how specific it is to the candidate's resume)
- elicit_detail: integer 1-10 (how likely it is to force a detailed answer under one minute)
- technical_depth: integer 1-10 (how well it assesses technical skill)
- clarity: integer 1-10 (clarity and lack of ambiguity)
- overall: string, one of ["Keep", "Improve", "Discard"]
- suggestion: a single short sentence (<= 30 words) describing the most important improvement.

Question to evaluate:
"""{q}"""

Return only a single-line JSON object.
'''
    try:
        resp = client.models.generate_content(model=MODEL, contents=prompt)
        # Some SDKs return resp.text
        raw = getattr(resp, 'text', str(resp))
        # Try to extract JSON substring if model added any commentary
        # Find first { and last }
        start = raw.find('{')
        end = raw.rfind('}')
        if start != -1 and end != -1 and end > start:
            json_str = raw[start:end+1]
            try:
                data = json.loads(json_str)
                return data, raw
            except Exception:
                # fallback to raw in results
                return {"id": qid, "question": q, "error": "could not parse JSON"}, raw
        else:
            return {"id": qid, "question": q, "error": "no json returned"}, raw
    except Exception as e:
        return {"id": qid, "question": q, "error": str(e)}, ""


def evaluate_answer(question, answer, qid=0):
    """Send the candidate's answer to the model and request a structured JSON evaluation."""
    prompt = f'''
You are an expert hiring interviewer and evaluator. Evaluate the following candidate ANSWER to the provided interview QUESTION. Return ONLY valid JSON (no extra commentary) with these fields:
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

QUESTION:
"""{question}"""

ANSWER:
"""{answer}"""

Return only a single-line JSON object.
'''
    try:
        resp = client.models.generate_content(model=MODEL, contents=prompt)
        raw = getattr(resp, 'text', str(resp))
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
        return {"id": qid, "question": question, "error": str(e)}, ""


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Evaluate interview questions or evaluate a user answer interactively.')
    parser.add_argument('--interactive', action='store_true', help='Ask one question and evaluate the user answer interactively')
    parser.add_argument('--question-index', type=int, default=1, help='Question index to use in interactive mode (1-based)')
    args = parser.parse_args()

    if args.interactive:
        if not INPUT_FILE.exists():
            print(f"Input file not found: {INPUT_FILE}")
            exit(1)
        questions = read_questions(INPUT_FILE)
        if not questions:
            print("No questions found in input file.")
            exit(1)
        idx = max(1, min(len(questions), args.question_index))
        question = questions[idx-1]
        print('\nQUESTION:')
        print(question)
        print('\nPlease type your answer. Finish with an empty line (press Enter twice).')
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
            print('No answer entered. Exiting.')
            exit(0)
        print('Evaluating your answer...')
        parsed, raw = evaluate_answer(question, answer, qid=idx)
        entry = {"mode": "interactive", "question_index": idx, "question": question, "answer": answer, "parsed": parsed, "raw": raw}
        with OUTPUT_FILE.open('a', encoding='utf-8') as out:
            out.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print('\nEvaluation result:')
        print(json.dumps(parsed, ensure_ascii=False, indent=2))
        print(f'Full raw model output and parsed JSON appended to {OUTPUT_FILE}')
        # mark todo
    else:
        if not INPUT_FILE.exists():
            print(f"Input file not found: {INPUT_FILE}")
            exit(1)

        questions = read_questions(INPUT_FILE)
        print(f"Found {len(questions)} questions. Evaluating one-by-one using {MODEL}...")

        results = []
        with OUTPUT_FILE.open('w', encoding='utf-8') as out:
            for i, q in enumerate(questions, start=1):
                print(f"Evaluating question {i}/{len(questions)}")
                data, raw = evaluate_question(q, i)
                # Save a JSON line with both parsed data and raw model output for auditing
                entry = {"parsed": data, "raw": raw}
                out.write(json.dumps(entry, ensure_ascii=False) + "\n")
                results.append(entry)

        print(f"Evaluations saved to {OUTPUT_FILE}")
