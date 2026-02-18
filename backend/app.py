from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from sqlalchemy.orm import sessionmaker
from models import init_db, Interview, Question, Answer
import json

# Import logic
from generate_interview_questions import (
    generate_interview_questions,
    parse_questions_to_list,
    extract_urls_from_text,
    extract_link_data,
    generate_link_based_questions,
)
from ask_and_evaluate import evaluate_answer
from convert_doc_to_text import convert_pdf_to_text, convert_docx_to_text

app = Flask(__name__)
CORS(app)

# Database Setup
engine = init_db()
Session = sessionmaker(bind=engine)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "framework": "flask", "db": "sqlite"})

@app.route('/api/upload_resume', methods=['POST'])
def upload_resume():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    suffix = Path(file.filename).suffix.lower()
    
    # Save temp
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp_path = tmp.name
        file.save(tmp_path)

    text = None
    try:
        if suffix == '.pdf':
            text = convert_pdf_to_text(tmp_path)
        elif suffix == '.docx':
            text = convert_docx_to_text(tmp_path)
        else:
            with open(tmp_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        try:
            os.remove(tmp_path)
        except:
            pass

    if not text:
        return jsonify({'error': 'Could not extract text'}), 500

    text = text.strip()

    # Save to DB
    session = Session()
    new_interview = Interview(candidate_name="Candidate", resume_text=text)
    session.add(new_interview)
    session.commit()
    interview_id = new_interview.id
    session.close()

    return jsonify({
        'resume_text': text,
        'interview_id': interview_id
    })

@app.route('/api/generate_questions', methods=['POST'])
def generate_questions():
    data = request.json
    resume_text = data.get('resume_text')
    interview_id = data.get('interview_id')
    num_questions = data.get('num_questions', 5)

    if not resume_text:
        return jsonify({'error': 'resume_text is required'}), 400

    raw = generate_interview_questions(resume_text, num_questions)
    if not raw:
        return jsonify({'error': 'Failed to generate questions'}), 500

    questions_list = parse_questions_to_list(raw)
    comma = ', '.join(questions_list)

    # Link logic
    urls = extract_urls_from_text(resume_text)
    link_questions = []
    if urls:
        try:
            link_data = extract_link_data(urls)
            link_questions = generate_link_based_questions(link_data, resume_text) or []
        except:
            pass

    # Save to DB if interview_id exists
    if interview_id:
        session = Session()
        # Save Generated
        for i, q_text in enumerate(questions_list):
            q = Question(interview_id=interview_id, text=q_text, order=i)
            session.add(q)
        # Save Link Based
        for i, q_text in enumerate(link_questions):
             q = Question(interview_id=interview_id, text=q_text, order=len(questions_list) + i)
             session.add(q)
        session.commit()
        session.close()

    return jsonify({
        "questions": comma,
        "questions_list": questions_list,
        "link_questions": link_questions,
    })

@app.route('/api/evaluate_answers', methods=['POST'])
def evaluate_answers():
    data = request.json
    answers = data.get('answers', [])
    interview_id = data.get('interview_id')

    if not answers:
        return jsonify({'error': 'answers list is empty'}), 400

    session = Session() if interview_id else None
    
    results = []
    agg = {
        "count": 0,
        "correctness_sum": 0, "specificity_sum": 0, "ownership_sum": 0, "clarity_sum": 0,
        "overall_counts": {"Strong": 0, "Acceptable": 0, "Weak": 0},
        "suggestions": []
    }

    for idx, item in enumerate(answers, start=1):
        q_text = item.get('question')
        a_text = item.get('answer')
        
        parsed, raw = evaluate_answer(q_text, a_text, qid=idx)
        
        # Save to DB
        if session:
            db_answer = Answer(
                interview_id=interview_id,
                question_text=q_text,
                answer_text=a_text,
                scores=parsed,
                feedback=parsed.get('feedback', '')
            )
            session.add(db_answer)

        results.append({"question": q_text, "answer": a_text, "parsed": parsed, "raw": raw})
        
        # Aggregation Logic
        agg["count"] += 1
        try:
            agg["correctness_sum"] += int(parsed.get("correctness", 0))
            agg["specificity_sum"] += int(parsed.get("specificity", 0))
            agg["ownership_sum"] += int(parsed.get("ownership", 0))
            agg["clarity_sum"] += int(parsed.get("clarity", 0))
        except: pass
        
        overall = parsed.get("overall")
        if overall in agg["overall_counts"]:
            agg["overall_counts"][overall] += 1
        
        if parsed.get("suggestion"):
            agg["suggestions"].append(parsed.get("suggestion"))

    if session:
        session.commit()
        session.close()

    # Final Stats
    if agg["count"] > 0:
        avg_scores = {
            "correctness": round(agg["correctness_sum"] / agg["count"], 1),
            "specificity": round(agg["specificity_sum"] / agg["count"], 1),
            "ownership": round(agg["ownership_sum"] / agg["count"], 1),
            "clarity": round(agg["clarity_sum"] / agg["count"], 1),
        }
    else:
        avg_scores = {"correctness": 0, "specificity": 0, "ownership": 0, "clarity": 0}

    # Recommendation
    strong = agg["overall_counts"].get("Strong", 0)
    acceptable = agg["overall_counts"].get("Acceptable", 0)
    weak = agg["overall_counts"].get("Weak", 0)
    
    if strong >= acceptable and strong >= weak:
        rec = "Strong candidate overall"
    elif acceptable >= strong and acceptable >= weak:
        rec = "Acceptable candidate with room for improvement"
    else:
        rec = "Weak performance overall; needs improvement"

    return jsonify({
        "average_scores": avg_scores,
        "counts": agg["overall_counts"],
        "recommendation": rec,
        "top_suggestions": agg["suggestions"][:3],
        "per_question": results
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=True)
