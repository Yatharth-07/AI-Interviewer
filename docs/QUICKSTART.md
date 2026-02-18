# 🚀 Quick Start Guide - AI Interviewer System

## ⚡ 60-Second Setup

### 1. Verify API Key
```bash
# Check .env file exists with your Gemini API key
type .env
```

Expected output:
```
GEMINI_API_KEY=AIzaSy...
```

### 2. Install Dependencies (First Time Only)
```bash
pip install -r requirements.txt
```

### 3. Upload Your First Resume
```bash
python resume_uploader.py "Resume_Yatharth Srivastava.txt" "Yatharth"
```

Or use interactive mode:
```bash
python main.py
# Select option 1 (Upload New Resume)
```

### 4. Conduct Interview
```bash
python dynamic_interview.py --candidate "Yatharth"
```

Or interactive:
```bash
python main.py
# Select option 3 (Conduct Interview)
```

---

## 📊 What Happens Automatically

When you upload a resume, the system:

✅ **Extracts Text** from PDF/DOCX/TXT
✅ **Analyzes Content** for red flags and inflated claims
✅ **Generates Questions** specific to the candidate's projects
✅ **Creates Audit Report** identifying weaknesses in resume

**All data saved in:** `resume_uploads/{candidate_name}/`

---

## 🎯 Typical Interview Session

### Question 1
```
QUESTION 1/5
────────────────────────────────────────
For your FullStack AI Engineer internship at Architekt...

🎤 Type your answer. Finish with an empty line (press Enter twice).
[You type your answer]
[Press Enter twice when done]

⏳ Evaluating your answer...
📊 Evaluation result:
{
  "correctness": 7,
  "specificity": 6,
  "ownership": 5,
  "clarity": 8,
  "overall": "Acceptable",
  "suggestion": "Provide specific metrics and implementation details"
}

🔄 Follow-up question detected:
You mention a 28% engagement increase. What was the engagement 
rate (in actual users/percentages) on day 1 vs. today?
[Answer follow-up if prompted]
```

### Continue Through All Questions
- System evaluates each answer automatically
- Generates follow-up questions for weak answers
- Saves all results to JSON file

### View Results
```
Results saved to: resume_uploads/Yatharth/interview_results.jsonl
```

---

## 📁 File Organization

After uploading a resume:

```
resume_uploads/
└── Yatharth/
    ├── resume.txt                    # Extracted resume text
    ├── interview_questions.txt       # 5 dynamic questions
    ├── resume_audit.txt             # Critical red flags
    ├── interview_results.jsonl      # Interview evaluation results
    └── metadata.json                # Upload metadata
```

---

## 🎮 Menu Options

### Option 1: Upload New Resume
- Upload PDF, DOCX, or TXT resume
- Questions generated automatically
- Audit report created

### Option 2: View Candidate List
- See all uploaded candidates
- Quick reference

### Option 3: Conduct Interview
- Select a candidate
- Answer 5 interview questions
- Get real-time evaluation

### Option 4: View Resume Audit
- See red flags in the resume
- Identifies inflated metrics
- Shows pressure questions

### Option 5: View Generated Questions
- See all interview questions
- Check question specificity
- Verify they target actual projects

### Option 6: View Candidate Summary
- Upload date
- Number of questions
- File format

---

## 💡 Tips for Best Results

### When Answering Questions
1. **Be Specific**: Use exact numbers, dates, and metrics
2. **Show Ownership**: Use "I implemented", not "we built"
3. **Provide Evidence**: Reference specific code, metrics, or results
4. **Give Context**: Explain technical decisions and challenges
5. **Answer in Depth**: Take 5-10 minutes per question

### Example Good Answer
```
"I personally designed and implemented the real-time streaming 
architecture using WebSockets with Node.js on the backend and 
React on the frontend. The API latency was reduced from 800ms 
to 120ms average response time (measured via New Relic). 
I integrated it with the Gemini API for AI responses, and 
implemented exponential backoff retry logic for reliability."
```

### Example Weak Answer
```
"I worked on the streaming feature with the team. We used 
WebSockets and it improved performance a lot."
```

---

## 📊 Understanding Evaluation Scores

Each answer gets scored 1-10 on:

| Metric | What It Measures |
|--------|-----------------|
| **Correctness** | Technical accuracy & completeness |
| **Specificity** | Use of exact numbers, dates, artifacts |
| **Ownership** | Evidence YOU personally did the work |
| **Clarity** | How well you explained it |
| **Overall** | Strong / Acceptable / Weak |

### Score Interpretation
- **8-10**: Excellent answer with specific details and ownership
- **5-7**: Acceptable answer with some details but could be more specific
- **1-4**: Weak answer, too vague or lacking evidence

---

## 🔧 Troubleshooting

### "No candidates found"
**Solution:** Upload a resume first
```bash
python resume_uploader.py "resume.pdf" "Name"
```

### "GEMINI_API_KEY not found"
**Solution:** Create `.env` file with your API key
```
GEMINI_API_KEY=your_api_key_here
```

### "Unsupported file format"
**Solution:** Use PDF, DOCX, or TXT format
```bash
python resume_uploader.py "resume.pdf" "Name"  # ✅ Works
python resume_uploader.py "resume.doc"  "Name"  # ❌ Doesn't work (.doc not .docx)
```

### Interview not saving results
**Solution:** Check write permissions and directory
```bash
# Manually create the directory
mkdir resume_uploads\YourCandidate
```

---

## 🎓 Example Workflow

### Step 1: Upload Resume (5 seconds)
```bash
python resume_uploader.py "Resume.pdf" "John Doe"
```

### Step 2: Review Generated Questions (2 minutes)
```bash
python main.py
# Select option 5 to view questions
```

### Step 3: Conduct Interview (20-30 minutes)
```bash
python dynamic_interview.py --candidate "John Doe"
# Answer 5 questions
# Respond to follow-ups
```

### Step 4: Review Results (2 minutes)
```bash
# Open resume_uploads/John Doe/interview_results.jsonl
# View evaluation scores
# Check overall performance
```

---

## 📈 Advanced Features

### Run Multiple Interviews
```bash
# Upload multiple candidates
python resume_uploader.py "resume1.pdf" "Candidate1"
python resume_uploader.py "resume2.pdf" "Candidate2"
python resume_uploader.py "resume3.pdf" "Candidate3"

# Interview each one
python dynamic_interview.py --candidate "Candidate1"
python dynamic_interview.py --candidate "Candidate2"
python dynamic_interview.py --candidate "Candidate3"
```

### Parse Interview Results (Python)
```python
import json
from pathlib import Path

results_file = Path('resume_uploads/Candidate/interview_results.jsonl')
scores = []

with results_file.open() as f:
    for line in f:
        result = json.loads(line)
        if 'parsed' in result:
            parsed = result['parsed']
            scores.append({
                'question': result['question_index'],
                'overall': parsed.get('overall'),
                'correctness': parsed.get('correctness'),
                'specificity': parsed.get('specificity'),
                'ownership': parsed.get('ownership'),
            })

# Print summary
for score in scores:
    print(f"Q{score['question']}: {score['overall']} "
          f"(Correctness: {score['correctness']}, "
          f"Specificity: {score['specificity']}, "
          f"Ownership: {score['ownership']})")
```

---

## 📞 Commands Reference

```bash
# Main interactive menu
python main.py

# Upload resume
python resume_uploader.py "<file_path>" "[candidate_name]"
python resume_uploader.py "Resume.pdf" "John Doe"

# List candidates
python main.py --list

# Conduct interview
python dynamic_interview.py --candidate "Candidate Name"
python dynamic_interview.py -c "Candidate Name"

# View questions
python main.py  # Then select option 5

# View audit
python main.py  # Then select option 4
```

---

## ✅ Verification Checklist

- [ ] `.env` file created with API key
- [ ] `requirements.txt` packages installed
- [ ] Resume file ready (PDF/DOCX/TXT)
- [ ] `resume_uploads/` directory exists (created automatically)
- [ ] Can run `python resume_uploader.py`
- [ ] Can run `python dynamic_interview.py`
- [ ] Results saved successfully

---

## 🎉 You're Ready!

Start with:
```bash
python main.py
```

Enjoy the AI Interviewer System! 🚀

---

**Need Help?** Check README.md for detailed documentation.
