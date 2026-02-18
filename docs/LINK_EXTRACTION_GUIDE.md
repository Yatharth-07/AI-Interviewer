# Link Extraction & Professional Profile Analysis

## Overview
The AI Interviewer now automatically extracts professional links (LinkedIn, GitHub, Portfolio, etc.) from resumes and generates **additional interview questions** based on this information.

## Features

### 1. **Automatic URL Detection**
- Scans resume text for URLs and links
- Categorizes links by platform (LinkedIn, GitHub, Portfolio)
- Removes duplicate URLs

### 2. **Platform-Specific Processing**

#### LinkedIn
- Extracts profile information from LinkedIn URLs
- Generates questions about professional journey and industry involvement
- Sample questions:
  - "Tell us about your professional journey as reflected in your LinkedIn profile."
  - "How do you maintain your professional network?"

#### GitHub
- Extracts GitHub username from profile URL
- Generates technical coding-focused questions
- Sample questions:
  - "What's your approach to writing clean, maintainable code?"
  - "Tell us about a challenging project in your GitHub repositories."
  - "How do you contribute to open source projects?"

#### Portfolio
- Extracts portfolio website information
- Generates questions about project selection and design choices
- Sample questions:
  - "Why did you choose these specific projects for your portfolio?"
  - "How do you balance aesthetics with functionality in your projects?"

### 3. **Smart Question Generation**
- Only generates questions if links are found
- Creates contextual questions based on extracted platform data
- Questions are specific and relevant to the candidate's profile

## How It Works

```
Resume Input
    ↓
Extract URLs (LinkedIn, GitHub, Portfolio, etc.)
    ↓
Categorize by Platform
    ↓
Extract Platform-Specific Data
    ↓
Generate Base Interview Questions (from resume content)
    ↓
Generate Additional Questions (from professional links)
    ↓
Combine & Save All Questions
```

## Usage

### Basic Usage
```bash
python generate_interview_questions.py
```

### With Custom Resume
```bash
python generate_interview_questions.py "path/to/resume.txt" "output.txt" 5
```

### Output
The system generates:
1. **Standard Questions** - From resume content analysis
2. **Link-Based Questions** - From detected professional profiles
3. **Combined Output** - All questions saved to file

## Example Resume Extract

```
John Doe
Senior Software Engineer

Experience:
- Built REST APIs using Python and FastAPI
- Led team of 3 junior developers

Links:
- LinkedIn: https://linkedin.com/in/johndoe
- GitHub: https://github.com/johndoe
- Portfolio: https://johndoe.dev
```

### Generated Questions Include:

**From Resume:**
1. "Tell us about your experience building REST APIs."
2. "How do you approach leading junior developers?"

**From Links:**
3. "What aspects of your professional journey do you highlight on LinkedIn?"
4. "Can you walk us through one of your GitHub projects?"
5. "What was your design philosophy for your portfolio?"

## Module: `link_extractor.py`

### Main Functions

#### `extract_urls_from_text(text)`
Extracts all URLs from resume text using regex pattern matching.

**Returns:** List of unique URLs

#### `extract_link_data(urls)`
Processes URLs and extracts platform-specific information.

**Returns:** Dictionary with categorized link data

#### `generate_link_based_questions(extracted_data, resume_text)`
Generates AI-powered interview questions based on extracted link data.

**Returns:** List of questions

#### `generate_link_summary(extracted_data)`
Creates a formatted summary of detected professional links.

**Returns:** Summary string

## Configuration

Edit `link_extractor.py` to customize:
- Timeout for URL requests: `REQUEST_TIMEOUT = 5`
- Supported platforms: Add more in `categorize_urls()`
- Question generation model: `MODEL = "gemini-2.5-flash"`

## Error Handling

- ✓ No links found → Continue with resume-based questions only
- ✓ Link extraction fails → Gracefully skip and continue
- ✓ API errors → Fallback to standard question generation
- ✓ Invalid URLs → Automatically filtered out

## Example Output

```
==============================================================
EXTRACTED PROFESSIONAL LINKS:
==============================================================
✓ LinkedIn: 1 profile(s)
✓ GitHub: 1 profile(s)
✓ Portfolio: 1 website(s)
==============================================================

ADDITIONAL INTERVIEW QUESTIONS (From Professional Links):
==============================================================
1. How do you showcase your technical growth on your LinkedIn profile?
2. Can you describe your contribution strategy to open source projects?
3. What inspired your portfolio design and project selection?
==============================================================
```

## Future Enhancements

- [ ] LinkedIn API integration for deeper profile analysis
- [ ] GitHub API integration to analyze repo contributions
- [ ] Portfolio website scraping to understand project details
- [ ] Social media sentiment analysis
- [ ] Verification of claimed skills against actual work samples

## Troubleshooting

### No Questions Generated from Links
- Check if URLs are properly formatted
- Verify Gemini API key is valid
- Check internet connectivity

### Duplicate Questions
- Module automatically deduplicates questions
- Check resume for repeated content

### Missing Links
- Ensure URLs are in standard format: `https://example.com`
- Support for `www.example.com` format as well
