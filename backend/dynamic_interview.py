"""
Dynamic Interview System
Conducts interviews with dynamically generated questions based on uploaded resumes
"""
import os
import json
from pathlib import Path
from dotenv import load_dotenv
import google.genai as genai
import argparse

# Optional speech packages
try:
    import speech_recognition as sr
    STT_MODULE_AVAILABLE = True
except Exception:
    sr = None
    STT_MODULE_AVAILABLE = False

try:
    import pyttsx3
    TTS_MODULE_AVAILABLE = True
except Exception:
    pyttsx3 = None
    TTS_MODULE_AVAILABLE = False

# Load environment and configure client
load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')
if not API_KEY:
    print('Error: GEMINI_API_KEY not found in .env')
    exit(1)
client = genai.Client(api_key=API_KEY)

MODEL = 'gemini-2.5-flash'

# Will be set by CLI flags
USE_STT = False
USE_TTS = False


def speak(text: str):
    """Speak text if TTS enabled, otherwise print."""
    if USE_TTS and TTS_MODULE_AVAILABLE:
        try:
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except Exception:
            print(text)
    else:
        print(text)


def listen_for_answer():
    """Listen from the default microphone and return transcribed text.
    Falls back to None on failure.
    """
    if not STT_MODULE_AVAILABLE:
        return None
    r = sr.Recognizer()
    mic = None
    try:
        mic = sr.Microphone()
    except Exception:
        return None
    with mic as source:
        print('(Listening... speak now; silence to finish)')
        r.adjust_for_ambient_noise(source, duration=0.8)
        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=120)
        except Exception:
            return None
    try:
        text = r.recognize_google(audio)
        return text
    except Exception:
        return None


def read_all_questions(questions_text):
    """Parse questions from either newline-separated or comma-separated format."""
    if not questions_text:
        return []
    
    # Try newline separation first (preferred)
    if '\n' in questions_text:
        questions = [q.strip() for q in questions_text.split('\n') if q.strip()]
    else:
        # Fallback to comma separation
        parts = questions_text.split('?, ')
        questions = []
        for i, p in enumerate(parts):
            q = p.strip()
            if not q.endswith('?'):
                q += '?'
            questions.append(q)
    
    # Ensure all questions end with ?
    formatted = []
    for q in questions:
        q = q.strip()
        if q and not q.endswith('?'):
            q += '?'
        if q:
            formatted.append(q)
    
    return formatted


def evaluate_answer(question, answer, qid=1):
    """Evaluate a candidate's answer using Gemini API."""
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


def list_candidates():
    """List available candidates."""
    uploads_dir = Path('resume_uploads')
    if not uploads_dir.exists():
        return []
    
    candidates = [d.name for d in uploads_dir.iterdir() if d.is_dir()]
    return candidates


def get_candidate_questions(candidate_name):
    """Get questions for a specific candidate."""
    questions_file = Path('resume_uploads') / candidate_name / 'interview_questions.txt'
    
    if not questions_file.exists():
        return None
    
    return questions_file.read_text(encoding='utf-8')


def conduct_interview(candidate_name, output_file=None):
    """
    Conduct an interview for a specific candidate using their generated questions.
    
    Args:
        candidate_name: Name of the candidate
        output_file: Optional custom output file path
    """
    # Get questions for candidate
    questions_text = get_candidate_questions(candidate_name)
    if not questions_text:
        print(f'❌ No interview questions found for candidate: {candidate_name}')
        return False
    
    # Set output file
    if output_file is None:
        output_file = Path('resume_uploads') / candidate_name / 'interview_results.jsonl'
    else:
        output_file = Path(output_file)
    
    # Create output directory if needed
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Clear output file if it exists
    if output_file.exists():
        output_file.unlink()
    
    # Parse questions
    questions = read_all_questions(questions_text)
    if not questions:
        print('❌ No questions found.')
        return False
    
    print(f'\n🎯 Starting Interview for: {candidate_name}')
    print(f'📝 Total Questions: {len(questions)}')
    print(f'💾 Results will be saved to: {output_file}')
    
    question_idx = 0
    
    while question_idx < len(questions):
        q = questions[question_idx]
        
        print(f'\n{"="*60}')
        print(f'QUESTION {question_idx + 1}/{len(questions)}')
        print(f'{"="*60}')
        print(f'\n{q}')
        print('\n🎤 Type your answer. Finish with an empty line (press Enter twice).')
        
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
            print('⏭️  No answer entered. Skipping to next question.')
            question_idx += 1
            continue
        
        print('\n⏳ Evaluating your answer...')
        parsed, raw = evaluate_answer(q, answer, qid=question_idx + 1)
        
        entry = {
            "candidate_name": candidate_name,
            "question_index": question_idx + 1,
            "mode": "ask_and_evaluate",
            "question": q,
            "answer": answer,
            "parsed": parsed,
            "raw": raw
        }
        with output_file.open('a', encoding='utf-8') as out:
            out.write(json.dumps(entry, ensure_ascii=False) + '\n')
        
        print('\n📊 Evaluation result:')
        print(json.dumps(parsed, ensure_ascii=False, indent=2))
        
        # Try to generate a follow-up question if the answer was weak/acceptable
        followup = generate_followup_question(q, answer, parsed)
        if followup:
            print(f'\n🔄 Follow-up question detected (weakness: {parsed.get("suggestion", "N/A")})')
            print(f'\n{followup}')
            print('\n🎤 Type your answer to the follow-up. Finish with an empty line.')
            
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
                print('\n⏳ Evaluating your follow-up answer...')
                followup_parsed, followup_raw = evaluate_answer(followup, followup_answer, qid=question_idx + 1)
                
                followup_entry = {
                    "candidate_name": candidate_name,
                    "question_index": question_idx + 1,
                    "mode": "followup",
                    "original_question": q,
                    "followup_question": followup,
                    "answer": followup_answer,
                    "parsed": followup_parsed,
                    "raw": followup_raw
                }
                with output_file.open('a', encoding='utf-8') as out:
                    out.write(json.dumps(followup_entry, ensure_ascii=False) + '\n')
                
                print('\n📊 Follow-up Evaluation result:')
                print(json.dumps(followup_parsed, ensure_ascii=False, indent=2))
        
        print(f'\n💾 Results saved to {output_file}')
        question_idx += 1
        
        # Pause before next question
        if question_idx < len(questions):
            print(f'\n{"="*60}')
            input(f'Press Enter to continue to Question {question_idx + 1}...')
    
    print(f'\n{"="*60}')
    print('✅ All questions answered! Interview complete!')
    print(f'📝 Results saved to: {output_file}')
    print(f'{"="*60}')
    
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Conduct dynamic interviews based on uploaded resumes')
    parser.add_argument('--candidate', '-c', type=str, help='Name of the candidate to interview')
    parser.add_argument('--list', '-l', action='store_true', help='List available candidates')
    parser.add_argument('--output', '-o', type=str, help='Custom output file path')
    parser.add_argument('--stt', action='store_true', help='Enable speech-to-text (microphone)')
    parser.add_argument('--tts', action='store_true', help='Enable text-to-speech')
    args = parser.parse_args()
    
    # Configure speech flags
    if args.stt:
        if STT_MODULE_AVAILABLE:
            USE_STT = True
        else:
            print('⚠️  STT requested but not available; falling back to typed input.')
    if args.tts:
        if TTS_MODULE_AVAILABLE:
            USE_TTS = True
        else:
            print('⚠️  TTS requested but not available; falling back to printed text.')
    
    if args.list:
        candidates = list_candidates()
        if candidates:
            print('\n📋 Available Candidates:')
            for i, name in enumerate(candidates, 1):
                print(f'  {i}. {name}')
        else:
            print('❌ No candidates found. Upload a resume first!')
    elif args.candidate:
        conduct_interview(args.candidate, args.output)
    else:
        # Interactive mode
        candidates = list_candidates()
        if not candidates:
            print('❌ No candidates found. Upload a resume first using: python resume_uploader.py <resume_file>')
            exit(1)
        
        print('\n🎯 Interview System - Select a Candidate:')
        for i, name in enumerate(candidates, 1):
            print(f'  {i}. {name}')
        
        choice = input('\nEnter candidate number: ').strip()
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(candidates):
                conduct_interview(candidates[idx], args.output)
            else:
                print('❌ Invalid selection.')
        except ValueError:
            print('❌ Invalid input.')
