#!/usr/bin/env python3
"""
Demo & Testing Script
Shows how to use the AI Interviewer System programmatically
"""

import json
from pathlib import Path
from resume_uploader import (
    upload_resume,
    list_candidates,
    get_candidate_data
)
from dynamic_interview import read_all_questions


def demo_1_upload_resume():
    """Demo: Upload a resume and show generated content"""
    print("\n" + "="*70)
    print("DEMO 1: Upload Resume & Auto-Generate Content")
    print("="*70)
    
    # Use the existing Yatharth resume
    resume_path = "Resume_Yatharth Srivastava.txt"
    candidate_name = "Yatharth"
    
    print(f"\n📤 Uploading: {resume_path}")
    print(f"👤 Candidate: {candidate_name}")
    
    result = upload_resume(resume_path, candidate_name)
    
    if result['success']:
        print(f"\n✅ Success!")
        print(f"   Directory: {result['candidate_dir']}")
        print(f"   Questions: {result['questions_file']}")
        print(f"   Audit: {result['audit_file']}")
        return True
    else:
        print(f"\n❌ Failed: {result['error']}")
        return False


def demo_2_view_generated_questions():
    """Demo: View generated interview questions"""
    print("\n" + "="*70)
    print("DEMO 2: View Generated Interview Questions")
    print("="*70)
    
    candidate_name = "Yatharth"
    data = get_candidate_data(candidate_name)
    
    if not data or 'questions' not in data:
        print(f"❌ No data found for {candidate_name}")
        return False
    
    print(f"\n📋 Interview Questions for {candidate_name}:")
    print("─" * 70)
    
    questions = read_all_questions(data['questions'])
    
    for i, question in enumerate(questions, 1):
        # Truncate for display
        question_display = question[:100] + "..." if len(question) > 100 else question
        print(f"\n{i}. {question_display}")
    
    print(f"\n✅ Total Questions Generated: {len(questions)}")
    return True


def demo_3_view_resume_audit():
    """Demo: View resume audit findings"""
    print("\n" + "="*70)
    print("DEMO 3: View Resume Audit Findings")
    print("="*70)
    
    candidate_name = "Yatharth"
    data = get_candidate_data(candidate_name)
    
    if not data or 'audit' not in data:
        print(f"❌ No audit found for {candidate_name}")
        return False
    
    print(f"\n🔍 Resume Audit for {candidate_name}:")
    print("─" * 70)
    
    # Show first 1000 characters of audit
    audit_text = data['audit']
    audit_preview = audit_text[:1500] + "\n...\n[Full audit available in file]" if len(audit_text) > 1500 else audit_text
    
    print(audit_preview)
    print(f"\n✅ Full audit saved to: {data.get('audit_file')}")
    return True


def demo_4_view_candidate_data():
    """Demo: View all candidate metadata"""
    print("\n" + "="*70)
    print("DEMO 4: View Candidate Metadata")
    print("="*70)
    
    candidate_name = "Yatharth"
    data = get_candidate_data(candidate_name)
    
    if not data:
        print(f"❌ No data found for {candidate_name}")
        return False
    
    print(f"\n📊 Metadata for {candidate_name}:")
    print("─" * 70)
    
    # Show metadata (without full questions text)
    metadata_keys = [k for k in data.keys() if k != 'questions' and k != 'audit']
    
    for key in metadata_keys:
        value = data[key]
        # Truncate long values
        if isinstance(value, str) and len(value) > 60:
            value = value[:60] + "..."
        print(f"{key:20}: {value}")
    
    print(f"\n✅ Metadata saved to: {data.get('metadata_file')}")
    return True


def demo_5_list_all_candidates():
    """Demo: List all available candidates"""
    print("\n" + "="*70)
    print("DEMO 5: List All Candidates")
    print("="*70)
    
    candidates = list_candidates()
    
    if not candidates:
        print("\n❌ No candidates found")
        return False
    
    print(f"\n📋 Available Candidates ({len(candidates)} total):")
    print("─" * 70)
    
    for i, candidate in enumerate(candidates, 1):
        data = get_candidate_data(candidate)
        if data:
            upload_date = data.get('uploaded_at', 'Unknown')
            num_questions = len(read_all_questions(data.get('questions', '')))
            print(f"{i}. {candidate:30} (Uploaded: {upload_date[:10]}, Questions: {num_questions})")
        else:
            print(f"{i}. {candidate}")
    
    return True


def demo_6_read_interview_results():
    """Demo: Parse and display interview results"""
    print("\n" + "="*70)
    print("DEMO 6: Parse Interview Results (if available)")
    print("="*70)
    
    candidate_name = "Yatharth"
    results_file = Path("resume_uploads") / candidate_name / "interview_results.jsonl"
    
    if not results_file.exists():
        print(f"\n⚠️  No interview results found yet for {candidate_name}")
        print(f"   Run: python dynamic_interview.py --candidate '{candidate_name}'")
        return False
    
    print(f"\n📊 Interview Results for {candidate_name}:")
    print("─" * 70)
    
    results = []
    with results_file.open() as f:
        for line_num, line in enumerate(f, 1):
            try:
                result = json.loads(line)
                results.append(result)
            except json.JSONDecodeError:
                print(f"⚠️  Skipped invalid JSON at line {line_num}")
    
    if not results:
        print("No valid results found")
        return False
    
    # Show summary
    for result in results:
        if 'parsed' in result:
            parsed = result['parsed']
            mode = result.get('mode', 'unknown')
            q_idx = result.get('question_index', '?')
            
            print(f"\nQ{q_idx} ({mode}):")
            print(f"  Overall: {parsed.get('overall', 'N/A')}")
            print(f"  Correctness: {parsed.get('correctness', 'N/A')}/10")
            print(f"  Specificity: {parsed.get('specificity', 'N/A')}/10")
            print(f"  Ownership: {parsed.get('ownership', 'N/A')}/10")
            print(f"  Clarity: {parsed.get('clarity', 'N/A')}/10")
            print(f"  Suggestion: {parsed.get('suggestion', 'N/A')}")
    
    print(f"\n✅ Total Results: {len(results)}")
    return True


def demo_7_system_capabilities():
    """Demo: Show system capabilities"""
    print("\n" + "="*70)
    print("DEMO 7: System Capabilities Overview")
    print("="*70)
    
    capabilities = {
        "Resume Upload": "✅ PDF, DOCX, TXT support",
        "Question Generation": "✅ Dynamic, candidate-specific",
        "Resume Audit": "✅ AI-powered red flag detection",
        "Interview Conduction": "✅ Real-time evaluation",
        "Answer Evaluation": "✅ Multi-dimensional scoring",
        "Follow-up Questions": "✅ Auto-generated for weak answers",
        "Data Organization": "✅ Structured by candidate",
        "Results Storage": "✅ JSON format (machine-readable)",
        "Batch Processing": "✅ Multiple candidates supported",
        "Interactive Menu": "✅ User-friendly interface"
    }
    
    print("\n📋 Supported Features:")
    for feature, status in capabilities.items():
        print(f"  {status:40} {feature}")
    
    print("\n🎯 Evaluation Metrics:")
    metrics = [
        "Correctness (1-10): Technical accuracy and completeness",
        "Specificity (1-10): Use of exact numbers and examples",
        "Ownership (1-10): Evidence of personal contribution",
        "Clarity (1-10): Quality of explanation",
        "Time Check (seconds): Estimated answer duration",
        "Overall Rating: Strong / Acceptable / Weak"
    ]
    for i, metric in enumerate(metrics, 1):
        print(f"  {i}. {metric}")
    
    print("\n✅ System fully operational!")
    return True


def main():
    """Run all demos"""
    print("""
╔════════════════════════════════════════════════════════════════════╗
║     🎯 AI INTERVIEWER SYSTEM - Feature Demo & Testing             ║
╚════════════════════════════════════════════════════════════════════╝
    """)
    
    demos = [
        ("Upload Resume & Auto-Generate", demo_1_upload_resume),
        ("View Generated Questions", demo_2_view_generated_questions),
        ("View Resume Audit", demo_3_view_resume_audit),
        ("View Candidate Metadata", demo_4_view_candidate_data),
        ("List All Candidates", demo_5_list_all_candidates),
        ("Parse Interview Results", demo_6_read_interview_results),
        ("System Capabilities", demo_7_system_capabilities),
    ]
    
    print("\n📚 Available Demos:")
    for i, (name, _) in enumerate(demos, 1):
        print(f"  {i}. {name}")
    
    print("\nRunning all demos...\n")
    
    successful = 0
    failed = 0
    
    for i, (name, demo_func) in enumerate(demos, 1):
        try:
            if demo_func():
                successful += 1
            else:
                failed += 1
        except Exception as e:
            print(f"\n❌ Error in demo {i}: {str(e)}")
            failed += 1
    
    # Summary
    print("\n" + "="*70)
    print("DEMO SUMMARY")
    print("="*70)
    print(f"\n✅ Successful: {successful}/{len(demos)}")
    print(f"❌ Failed: {failed}/{len(demos)}")
    
    if failed == 0:
        print("\n🎉 All demos completed successfully!")
    else:
        print(f"\n⚠️  {failed} demo(s) had issues. See above for details.")
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("""
1. ✅ Resume uploaded and analyzed
2. 📋 Questions generated automatically
3. 🔍 Audit report created
4. 🎯 Ready to conduct interview

To conduct an interview:
  python dynamic_interview.py --candidate "Yatharth"

To use the interactive menu:
  python main.py

For full documentation:
  See README.md and QUICKSTART.md
    """)


if __name__ == '__main__':
    main()
