import os
import json
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment and configure client
load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')
if not API_KEY:
    print('Error: GEMINI_API_KEY not found in .env')
    exit(1)
client = genai.Client(api_key=API_KEY)

MODEL = 'gemini-2.5-flash'
QUESTIONS_FILE = Path('interview_questions.txt')
OUTPUT_FILE = Path('evaluated_questions.txt')


def read_all_questions():
    """Read all questions from the file and return as a list."""
    if not QUESTIONS_FILE.exists():
        print(f'Questions file not found: {QUESTIONS_FILE}')
        return []
    text = QUESTIONS_FILE.read_text(encoding='utf-8').strip()
    # Split by '?, ' to get complete questions
    parts = text.split('?, ')
    questions = []
    for i, p in enumerate(parts):
        q = p.strip()
        if not q.endswith('?'):
            q += '?'
        questions.append(q)
    return questions


def evaluate_answer(question, answer, qid=1):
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
        resp = client.models.generate_content(model=MODEL, contents=prompt)
        followup = getattr(resp, 'text', str(resp)).strip()
        if not followup.endswith('?'):
            followup += '?'
        return followup
    except Exception as e:
        print(f'Error generating follow-up: {e}')
        return None


if __name__ == '__main__':
    questions = read_all_questions()
    if not questions or len(questions) < 2:
        print('Not enough questions found. Need at least 2 questions.')
        exit(1)

    # Start from question 2 (index 1)
    question_idx = 1
    round_num = 1

    while question_idx < len(questions) and round_num <= 10:  # Max 10 rounds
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
            round_num += 1
            continue

        print('\nEvaluating your answer...')
        parsed, raw = evaluate_answer(q, answer, qid=question_idx + 1)

        entry = {
            "round": round_num,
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
                    "round": round_num,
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

        print(f'\nFull results appended to {OUTPUT_FILE}')
        question_idx += 1
        round_num += 1

    print(f'\n{"="*60}')
    print('Interview complete!')
    print(f'{"="*60}')
