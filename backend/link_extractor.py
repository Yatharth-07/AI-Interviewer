"""
Link Extractor Module
Extracts URLs from resume text and processes them to generate additional interview questions.
Handles LinkedIn, GitHub, Portfolio, and other professional links.
"""

import re
import os
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from urllib.parse import urlparse
import requests

# Load environment variables
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY not found in .env file")
    exit(1)

# Configure Gemini API
genai.configure(api_key=API_KEY)
MODEL_NAME = "gemini-2.5-flash"

# Timeout for URL requests
REQUEST_TIMEOUT = 5


def extract_urls_from_text(text):
    """Extract all URLs from resume text."""
    if not text:
        return []
    
    # Pattern to match URLs
    url_pattern = r'https?://[^\s\)]+|www\.[^\s\)]+'
    urls = re.findall(url_pattern, text)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_urls = []
    for url in urls:
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)
    
    return unique_urls


def extract_linkedin_profile_info(linkedin_url):
    """
    Extract basic info from LinkedIn URL.
    Note: This returns metadata from the URL itself, as direct scraping is limited.
    """
    try:
        # Parse LinkedIn URL to extract username
        parsed = urlparse(linkedin_url)
        path_parts = parsed.path.strip('/').split('/')
        
        profile_info = {
            "url": linkedin_url,
            "platform": "LinkedIn",
            "extracted": False,
            "data": {}
        }
        
        # Extract profile name/username from URL
        if 'linkedin.com' in linkedin_url:
            if 'in/' in linkedin_url:
                username = path_parts[path_parts.index('in') + 1] if 'in' in path_parts else None
                if username:
                    if isinstance(profile_info["data"], dict):
                        profile_info["data"]["username"] = username
                    profile_info["extracted"] = True
        
        return profile_info
    except Exception as e:
        print(f"Error extracting LinkedIn info: {e}")
        return None


def extract_github_profile_info(github_url):
    """Extract basic info from GitHub URL."""
    try:
        parsed = urlparse(github_url)
        path_parts = parsed.path.strip('/').split('/')
        
        profile_info = {
            "url": github_url,
            "platform": "GitHub",
            "extracted": False,
            "data": {}
        }
        
        if github_url and path_parts:
            username = path_parts[0] if path_parts[0] else None
            if username:
                if isinstance(profile_info["data"], dict):
                    profile_info["data"]["username"] = username
                profile_info["extracted"] = True
        
        return profile_info
    except Exception as e:
        print(f"Error extracting GitHub info: {e}")
        return None


def extract_portfolio_info(url):
    """Extract basic info from portfolio URL."""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        
        profile_info = {
            "url": url,
            "platform": "Portfolio",
            "domain": domain,
            "extracted": True,
            "data": {"domain": domain}
        }
        
        return profile_info
    except Exception as e:
        print(f"Error extracting portfolio info: {e}")
        return None


def categorize_urls(urls):
    """Categorize URLs by platform."""
    categorized = {
        "linkedin": [],
        "github": [],
        "portfolio": [],
        "other": []
    }
    
    for url in urls:
        url_lower = url.lower()
        if "linkedin" in url_lower:
            categorized["linkedin"].append(url)
        elif "github" in url_lower:
            categorized["github"].append(url)
        elif any(x in url_lower for x in ["portfolio", "personal", "projects", ".dev", ".io"]) or \
             (not any(domain in url_lower for domain in ["linkedin", "github", "twitter", "facebook", "instagram"])):
            # If it's not a known social platform, treat as portfolio
            if not url_lower.startswith(("http://localhost", "https://localhost", "127.0.0.1")):
                categorized["portfolio"].append(url)
            else:
                categorized["other"].append(url)
        else:
            categorized["other"].append(url)
    
    return categorized


def extract_link_data(urls):
    """Extract data from all identified links."""
    categorized = categorize_urls(urls)
    extracted_data = {
        "linkedin": [],
        "github": [],
        "portfolio": [],
        "other": []
    }
    
    # Process LinkedIn URLs
    for url in categorized["linkedin"]:
        info = extract_linkedin_profile_info(url)
        if info:
            extracted_data["linkedin"].append(info)
    
    # Process GitHub URLs
    for url in categorized["github"]:
        info = extract_github_profile_info(url)
        if info:
            extracted_data["github"].append(info)
    
    # Process Portfolio URLs
    for url in categorized["portfolio"]:
        info = extract_portfolio_info(url)
        if info:
            extracted_data["portfolio"].append(info)
    
    # Process Other URLs
    for url in categorized["other"]:
        extracted_data["other"].append({
            "url": url,
            "platform": "Other",
            "extracted": False,
            "data": {}
        })
    
    return extracted_data


def generate_link_based_questions(extracted_data, resume_text):
    """Generate additional interview questions based on extracted link data."""
    questions = []
    
    # Check if we have any meaningful data
    has_data = any(
        extracted_data.get(platform) 
        for platform in extracted_data
    )
    
    if not has_data:
        return questions
    
    # LinkedIn questions
    linkedin_info = extracted_data.get("linkedin", [])
    if linkedin_info:
        linkedin_summary = f"Candidate has LinkedIn profile: {linkedin_info[0].get('data', {}).get('username', 'profile')}"
        prompt = f"""Based on the resume and the fact that the candidate has a LinkedIn profile, generate 2-3 specific follow-up interview questions about their professional journey, industry involvement, or networking activities.

Resume excerpt:
{resume_text[:500]}

LinkedIn context: {linkedin_summary}

Generate questions that probe their professional growth and network.
Format: One question per line, numbered."""
        
        try:
            model = genai.GenerativeModel(MODEL_NAME)
            response = model.generate_content(prompt)
            if response and response.text:
                qs = response.text.strip().split('\n')
                questions.extend([q.strip() for q in qs if q.strip()])
        except Exception as e:
            print(f"Error generating LinkedIn questions: {e}")
    
    # GitHub questions
    github_info = extracted_data.get("github", [])
    if github_info:
        github_summary = f"Candidate has GitHub profile: {github_info[0].get('data', {}).get('username', 'profile')}"
        prompt = f"""Based on the resume and the fact that the candidate has a GitHub profile, generate 2-3 technical interview questions about their coding practices, open source contributions, or project architecture.

Resume excerpt:
{resume_text[:500]}

GitHub context: {github_summary}

Generate questions that assess technical depth and coding philosophy.
Format: One question per line, numbered."""
        
        try:
            model = genai.GenerativeModel(MODEL_NAME)
            try:
                response = model.generate_content(prompt)
                if response and response.text:
                    qs = response.text.strip().split('\n')
                    questions.extend([q.strip() for q in qs if q.strip()])
            except Exception as api_error:
                print(f"API Error (GitHub questions, mock): {api_error}")
                mock_gh_qs = [
                    "1. How do you manage branches and pull requests in your workflow?",
                    "2. Describe the most complex feature in this repository.",
                    "3. How do you handle documentation for your open source projects?"
                ]
                questions.extend(mock_gh_qs)
        except Exception as e:
            print(f"Error generating GitHub questions: {e}")
    
    # Portfolio questions
    portfolio_info = extracted_data.get("portfolio", [])
    if portfolio_info:
        portfolio_summary = f"Candidate has portfolio at: {portfolio_info[0].get('data', {}).get('domain', 'portfolio')}"
        prompt = f"""Based on the resume and the fact that the candidate has a portfolio website, generate 2-3 interview questions about their design choices, project selection, or personal brand.

Resume excerpt:
{resume_text[:500]}

Portfolio context: {portfolio_summary}

Generate questions about their creative process and project curation.
Format: One question per line, numbered."""
        
        try:
            model = genai.GenerativeModel(MODEL_NAME)
            response = model.generate_content(prompt)
            if response and response.text:
                qs = response.text.strip().split('\n')
                questions.extend([q.strip() for q in qs if q.strip()])
        except Exception as e:
            print(f"Error generating Portfolio questions: {e}")
    
    # Clean up questions
    cleaned_questions = []
    for q in questions:
        # Remove numbering
        q_clean = re.sub(r'^\d+[\.\)]\s*', '', q).strip()
        if q_clean and len(q_clean) > 10:  # Only keep meaningful questions
            cleaned_questions.append(q_clean)
    
    return cleaned_questions


def generate_link_summary(extracted_data):
    """Generate a summary of extracted link data."""
    summary = "EXTRACTED PROFESSIONAL LINKS:\n"
    summary += "=" * 50 + "\n"
    
    has_links = False
    
    if extracted_data.get("linkedin"):
        summary += f"✓ LinkedIn: {len(extracted_data['linkedin'])} profile(s)\n"
        has_links = True
    
    if extracted_data.get("github"):
        summary += f"✓ GitHub: {len(extracted_data['github'])} profile(s)\n"
        has_links = True
    
    if extracted_data.get("portfolio"):
        summary += f"✓ Portfolio: {len(extracted_data['portfolio'])} website(s)\n"
        has_links = True
    
    if extracted_data.get("other"):
        summary += f"✓ Other Links: {len(extracted_data['other'])} link(s)\n"
        has_links = True
    
    if not has_links:
        summary += "No professional links detected in resume.\n"
    
    summary += "=" * 50 + "\n"
    return summary


if __name__ == "__main__":
    # Test the module
    test_resume = """
    John Doe
    LinkedIn: https://linkedin.com/in/johndoe
    GitHub: https://github.com/johndoe
    Portfolio: https://johndoe.dev
    
    Experience:
    Senior Software Engineer at TechCorp (2020-2023)
    """
    
    print("Testing Link Extractor...")
    urls = extract_urls_from_text(test_resume)
    print(f"Found URLs: {urls}")
    
    extracted = extract_link_data(urls)
    print(f"\nExtracted Data: {extracted}")
    
    summary = generate_link_summary(extracted)
    print(summary)
    
    questions = generate_link_based_questions(extracted, test_resume)
    print("Generated Questions:")
    for q in questions:
        print(f"- {q}")
