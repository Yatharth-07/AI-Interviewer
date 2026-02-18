import os
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from link_extractor import (
    extract_urls_from_text,
    extract_link_data,
    generate_link_based_questions,
    generate_link_summary
)

# ... (API_KEY check remains)

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY not found in .env file")
    exit(1)

# Configure Gemini API
genai.configure(api_key=API_KEY)


def read_resume_text(file_path):
    # ... (same)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading resume: {e}")
        return None



def extract_key_terms(text):
    """Extract potential project names and technical terms from resume text."""
    import re
    
    # 1. Extract potential Project Headers
    # Look for lines that look like "Project Name (Tech Stack)"
    # Exclude common section headers
    candidates = re.findall(r'^\s*([A-Z][A-Za-z0-9\-_ ]+?)\s*\(', text, re.MULTILINE)
    
    ignore_list = ["PROJECTS", "EDUCATION", "EXPERIENCE", "SKILLS", "CERTIFICATIONS", "HONORS", "AWARDS", "SUMMARY", "REPOSITORY", "LINK", "GITHUB", "CODE", "SOURCE"]
    projects = []
    for c in candidates:
        clean = c.strip()
        if clean.upper() not in ignore_list and len(clean) > 3:
            projects.append(clean)
    
    # 2. Extract technical skills (simple heuristic: common tech keywords)
    common_tech = ["Python", "Java", "React", "Node.js", "AWS", "Docker", "Kubernetes", "SQL", "NoSQL", "TensorFlow", "PyTorch", "Javascript", "TypeScript", "C++", "Go", "Rust"]
    found_tech = []
    for tech in common_tech:
        if re.search(r'\b' + re.escape(tech) + r'\b', text, re.IGNORECASE):
            found_tech.append(tech)
            
    return projects[:3], found_tech[:3]


def generate_smart_fallback(resume_text, num_questions=5):
    """Generate specific questions using regex extraction when API fails."""
    projects, skills = extract_key_terms(resume_text)
    
    questions = []
    
    # Q1: Project specific
    if projects:
        questions.append(f"1. Can you describe the most challenging aspect of your project '{projects[0]}'?")
    else:
        questions.append("1. Tell me about the most technically complex project you have worked on.")

    # Q2: Skill specific
    if skills:
        questions.append(f"2. You mentioned {skills[0]} in your resume. How have you applied this in a real-world scenario?")
    else:
        questions.append("2. What is your strongest technical skill and how do you stay updated with it?")
        
    # Q3: Another project or skill
    if len(projects) > 1:
         questions.append(f"3. In your '{projects[1]}' project, what specific design decisions did you make?")
    elif len(skills) > 1:
         questions.append(f"3. Compare your experience with {skills[0]} versus {skills[1]}. Which do you prefer and why?")
    else:
        questions.append("3. Describe a time you had to debug a difficult production issue.")
        
    # Fill remaining
    defaults = [
        "4. How do you approach testing and quality assurance in your development process?",
        "5. Describe a situation where you had a technical disagreement with a teammate. How did you resolve it?"
    ]
    
    current_count = len(questions)
    questions.extend(defaults[:num_questions - current_count])
    
    return "\n".join(questions[:num_questions])


def generate_interview_questions(resume_text, num_questions=5):
    """Generate interview questions based on resume using Gemini API."""
    try:
        prompt = f"""You are an expert technical interviewer. I will provide you with a candidate's resume. Your goal is to generate {num_questions} highly specific and technical interview questions that verify the candidate's specific claims.
    
    Resume:
    {resume_text}
    
    CRITICAL RULES:
    1.  **Strictly Resume-Based**: Every single question MUST explicitly reference a specific project, job role, or technology listed in the provided resume.
    2.  **No Generic Questions**:
        *   ABSOLUTELY FORBIDDEN: "Describe the most complex feature in this repository", "Tell me about a challenge", "What are your strengths/weaknesses".
        *   REQUIRED FORMAT: "In your project [Project Name], you mentioned using [Technology]. How did you implement [Specific Feature]?" or "At [Company Name], how did you handle [Specific Task]?"
    3.  **Technical Depth**: Ask about design decisions, architectural trade-offs, and specific implementations related to *their* stated experience.
    4.  **Context Aware**: Do not assume the candidate wrote "this repository" or "the code" running this interview. Only refer to repositories explicitly linked in the resume.
    
    OUTPUT FORMAT:
    Return ONLY the numbered list of {num_questions} questions. No intro. No outro.
    """
        model = genai.GenerativeModel("gemini-1.5-flash") # Use stable model name
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as api_error:
            with open("api_error.log", "w") as err_file:
                err_file.write(str(api_error))
            print(f"API Error (using smart fallback): {api_error}")
            return generate_smart_fallback(resume_text, num_questions)
            
    except Exception as e:
        print(f"Error generating questions: {e}")
        return None



def save_questions(questions, output_file):
    """Save generated questions to a file."""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(questions)
        print(f"Interview questions saved to: {output_file}")
        return True
    except Exception as e:
        print(f"Error saving questions: {e}")
        return False


def parse_questions_to_list(raw_text):
    """Parse raw model output into a list of questions, robust against commas."""
    if not raw_text:
        return []

    lines = []
    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
            
        # heuristic: if a line is a conversational preamble, it likely doesn't end with ? 
        # But some headers might not. 
        # stricter check: must start with a number or bullet OR end with ?
        import re
        is_numbered = re.match(r'^[\d\-\*\u2022]+[\.\)\s]', line)
        if not is_numbered and not line.endswith('?'):
            # likely a preamble like "Here are the questions:"
            continue

        # Strip leading numbering/bullets
        line = re.sub(r'^[\s\d\)\.\-\*\u2022]+', '', line)
        # Remove leading quoted text markers
        line = line.strip(' "\'')
        # Clean up multiple spaces
        line = re.sub(r'\s{2,}', ' ', line)
        
        if line and len(line) > 10: # ignore very short junk
             lines.append(line)

    return lines


def format_questions_comma(raw_text):
    """Legacy wrapper: Convert raw output to comma-separated string."""
    q_list = parse_questions_to_list(raw_text)
    return ', '.join(q_list)


if __name__ == "__main__":
    import sys
    
    # Default resume file
    resume_file = "Resume_Yatharth Srivastava.txt"
    output_file = "interview_questions.txt"
    num_questions = 5
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        resume_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    if len(sys.argv) > 3:
        num_questions = int(sys.argv[3])
    
    # Read resume
    print(f"Reading resume from: {resume_file}")
    resume_text = read_resume_text(resume_file)
    
    if resume_text is None:
        print("Failed to read resume text.")
        exit(1)
    
    print(f"Generating {num_questions} interview questions...")
    questions = generate_interview_questions(resume_text, num_questions)
    
    if questions is None:
        print("Failed to generate interview questions.")
        exit(1)
    
    print("\n" + "="*60)
    print("GENERATED INTERVIEW QUESTIONS (From Resume Content):")
    print("="*60)
    print(questions)
    
    # Extract links from resume
    print("\n" + "="*60)
    print("EXTRACTING PROFESSIONAL LINKS...")
    print("="*60)
    urls = extract_urls_from_text(resume_text)
    
    link_based_questions = []
    if urls:
        print(f"\nFound {len(urls)} URL(s) in resume:")
        for url in urls:
            print(f"  - {url}")
        
        # Extract data from links
        extracted_data = extract_link_data(urls)
        
        # Print summary
        print("\n" + generate_link_summary(extracted_data))
        
        # Generate link-based questions
        print("Generating additional interview questions from links...")
        link_based_questions = generate_link_based_questions(extracted_data, resume_text)
        
        if link_based_questions:
            print("\nADDITIONAL INTERVIEW QUESTIONS (From Professional Links):")
            print("="*60)
            for i, q in enumerate(link_based_questions, 1):
                print(f"{i}. {q}")
            print("="*60)
        else:
            print("No additional questions could be generated from links.")
    else:
        print("\nNo URLs found in resume. Skipping link-based question generation.")
    
    # Combine all questions
    all_questions = questions
    if link_based_questions:
        all_questions += "\n\n[ADDITIONAL QUESTIONS FROM PROFESSIONAL LINKS]\n" + "\n".join(link_based_questions)
    
    print("\n" + "="*60)
    print("FINAL COMBINED INTERVIEW QUESTIONS:")
    print("="*60)
    print(all_questions)
    print("="*60)
    
    # Format into comma-separated questions and save
    comma_questions = format_questions_comma(all_questions)
    if comma_questions:
        # overwrite output_file with clean comma-separated list
        save_questions(comma_questions, output_file)
    else:
        # fallback to raw output
        save_questions(all_questions, output_file)
