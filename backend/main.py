#!/usr/bin/env python3
"""
AI Interviewer System - Main Orchestrator
Handles resume uploads, analysis, and dynamic interview conduction
"""
import sys
from pathlib import Path
from resume_uploader import upload_resume, list_candidates, get_candidate_data


def print_banner():
    """Print system banner."""
    print("""
╔═════════════════════════════════════════════════════════════╗
║          🎯 AI INTERVIEWER SYSTEM - Main Console            ║
║     Dynamic Resume Analysis & Interview Generation          ║
╚═════════════════════════════════════════════════════════════╝
    """)


def show_menu():
    """Display main menu."""
    print("""
📋 MAIN MENU
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 📤 Upload New Resume
2. 📋 View Candidate List
3. 🎯 Conduct Interview
4. 🔍 View Resume Audit
5. 📝 View Generated Questions
6. 👁️ View Candidate Summary
7. ❌ Exit

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)


def handle_upload_resume():
    """Handle resume upload."""
    print('\n📤 UPLOAD NEW RESUME')
    print('─' * 50)
    
    resume_path = input('Enter path to resume file (PDF, DOCX, or TXT): ').strip()
    if not resume_path:
        print('❌ No path provided.')
        return
    
    candidate_name = input('Enter candidate name (optional, press Enter to auto-detect): ').strip()
    if not candidate_name:
        candidate_name = None
    
    result = upload_resume(resume_path, candidate_name)
    
    if result['success']:
        print(f"\n✅ {result['message']}")
        print(f"\n📁 Details:")
        print(f"   Candidate: {result['candidate_name']}")
        print(f"   Directory: {result['candidate_dir']}")
        print(f"   Questions: {result['questions_file']}")
        print(f"   Audit: {result['audit_file']}")
    else:
        print(f"\n❌ Error: {result['error']}")


def handle_view_candidates():
    """Display list of candidates."""
    print('\n📋 CANDIDATE LIST')
    print('─' * 50)
    
    candidates = list_candidates()
    if not candidates:
        print('No candidates found. Upload a resume first!')
        return
    
    for i, name in enumerate(candidates, 1):
        print(f'{i}. {name}')
    
    return candidates


def handle_view_audit():
    """View resume audit for a candidate."""
    print('\n🔍 VIEW RESUME AUDIT')
    print('─' * 50)
    
    candidates = list_candidates()
    if not candidates:
        print('No candidates found.')
        return
    
    for i, name in enumerate(candidates, 1):
        print(f'{i}. {name}')
    
    choice = input('\nSelect candidate number: ').strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(candidates):
            candidate_name = candidates[idx]
            data = get_candidate_data(candidate_name)
            
            if data and 'audit' in data:
                print(f'\n📄 Audit Report for {candidate_name}:')
                print('─' * 50)
                print(data['audit'])
            else:
                print('❌ Audit report not found.')
        else:
            print('❌ Invalid selection.')
    except ValueError:
        print('❌ Invalid input.')


def handle_view_questions():
    """View generated questions for a candidate."""
    print('\n📝 VIEW GENERATED QUESTIONS')
    print('─' * 50)
    
    candidates = list_candidates()
    if not candidates:
        print('No candidates found.')
        return
    
    for i, name in enumerate(candidates, 1):
        print(f'{i}. {name}')
    
    choice = input('\nSelect candidate number: ').strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(candidates):
            candidate_name = candidates[idx]
            data = get_candidate_data(candidate_name)
            
            if data and 'questions' in data:
                print(f'\n❓ Interview Questions for {candidate_name}:')
                print('─' * 50)
                questions = data['questions'].split(', ')
                for i, q in enumerate(questions, 1):
                    print(f'{i}. {q}')
            else:
                print('❌ Questions not found.')
        else:
            print('❌ Invalid selection.')
    except ValueError:
        print('❌ Invalid input.')


def handle_view_summary():
    """View candidate summary."""
    print('\n👁️ CANDIDATE SUMMARY')
    print('─' * 50)
    
    candidates = list_candidates()
    if not candidates:
        print('No candidates found.')
        return
    
    for i, name in enumerate(candidates, 1):
        print(f'{i}. {name}')
    
    choice = input('\nSelect candidate number: ').strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(candidates):
            candidate_name = candidates[idx]
            data = get_candidate_data(candidate_name)
            
            if data:
                print(f'\n📊 Summary for {candidate_name}:')
                print('─' * 50)
                print(f'✓ Resume uploaded: {data.get("uploaded_at", "Unknown")}')
                print(f'✓ Resume format: {data.get("file_format", "Unknown")}')
                print(f'✓ Questions generated: Yes')
                print(f'✓ Audit analysis: Yes')
                
                if 'questions' in data:
                    num_questions = len(data['questions'].split(', '))
                    print(f'✓ Number of interview questions: {num_questions}')
            else:
                print('❌ Candidate data not found.')
        else:
            print('❌ Invalid selection.')
    except ValueError:
        print('❌ Invalid input.')


def handle_conduct_interview():
    """Conduct interview for a candidate."""
    print('\n🎯 CONDUCT INTERVIEW')
    print('─' * 50)
    
    candidates = list_candidates()
    if not candidates:
        print('No candidates found. Upload a resume first!')
        return
    
    for i, name in enumerate(candidates, 1):
        print(f'{i}. {name}')
    
    choice = input('\nSelect candidate number: ').strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(candidates):
            candidate_name = candidates[idx]
            print(f'\n🚀 Launching interview for {candidate_name}...')
            print('Please wait while the interview system initializes...\n')
            
            # Import and run dynamic_interview
            from dynamic_interview import conduct_interview
            conduct_interview(candidate_name)
        else:
            print('❌ Invalid selection.')
    except ValueError:
        print('❌ Invalid input.')


def main():
    """Main menu loop."""
    print_banner()
    
    while True:
        show_menu()
        choice = input('Enter your choice (1-7): ').strip()
        
        if choice == '1':
            handle_upload_resume()
        elif choice == '2':
            handle_view_candidates()
        elif choice == '3':
            handle_conduct_interview()
        elif choice == '4':
            handle_view_audit()
        elif choice == '5':
            handle_view_questions()
        elif choice == '6':
            handle_view_summary()
        elif choice == '7':
            print('\n👋 Goodbye!')
            break
        else:
            print('❌ Invalid choice. Please try again.')
        
        input('\n👉 Press Enter to continue...')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Command-line mode
        if sys.argv[1] == '--upload' and len(sys.argv) > 2:
            resume_path = sys.argv[2]
            candidate_name = sys.argv[3] if len(sys.argv) > 3 else None
            result = upload_resume(resume_path, candidate_name)
            
            if result['success']:
                print(f"✅ {result['message']}")
            else:
                print(f"❌ Error: {result['error']}")
        elif sys.argv[1] == '--list':
            candidates = list_candidates()
            if candidates:
                print('\n📋 Available Candidates:')
                for i, name in enumerate(candidates, 1):
                    print(f'  {i}. {name}')
            else:
                print('No candidates found.')
        elif sys.argv[1] == '--interview' and len(sys.argv) > 2:
            from dynamic_interview import conduct_interview
            conduct_interview(sys.argv[2])
        else:
            print('Usage:')
            print('  python main.py --upload <resume_path> [candidate_name]')
            print('  python main.py --list')
            print('  python main.py --interview <candidate_name>')
            print('  python main.py (interactive mode)')
    else:
        # Interactive mode
        main()
