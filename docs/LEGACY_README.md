# AI Interviewer

An automated mock interview application powered by **Google Gemini API**, built with **React** (Frontend) and **Flask** (Backend).

## Key Features
*   **Resume Parsing**: Accepts PDF/DOCX and extracts key skills.
*   **Dynamic Question Generation**: Uses Gemini to generate tailored questions based on the resume.
*   **Interactive Voice Interview**: Real-time Speech-to-Text and Text-to-Speech interaction.
*   **Critical Evaluation**: Provides immediate, actionable feedback on answers (Clarity, Specificity, etc.).
*   **"Neon Glass" UI**: A modern, vibrant, and accessible user interface.
*   **Resilience**: Falls back to offline mode ("Smart Mock") if API limits are reached.

## Technical Decisions
### Backend Architecture (Flask + SQLite)
*   **Flask**: Chosen for simplicity and direct control over request handling.
*   **SQLite + SQLAlchemy**: A lightweight relational database stores interview sessions (`Interviews`, `Questions`, `Answers`), allowing persistence and future analytics.
*   **Structure**:
    *   `app.py`: Main entry point and API routes.
    *   `models.py`: Database schema definitions.
    *   `generate_interview_questions.py` / `ask_and_evaluate.py`: Modular logic for AI interaction.

### Frontend Architecture (React + Shadcn/UI)
*   **State Management**: `App.jsx` manages the session flow (`welcome` -> `landing` -> `interview` -> `results`).
*   **Styling**: **Tailwind CSS** with custom glassmorphism utilities (`glass-card`, `neon-button`) for a unified aesthetic.
*   **Resilience**: `InterviewPage.jsx` implements retry logic and graceful visual feedback if the backend is slow.

## Setup & Running
1.  **Backend**:
    ```bash
    pip install -r requirements.txt
    python app.py
    ```
2.  **Frontend**:
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

## Testing
Run automated backend tests:
```bash
pytest
```

## AI Guidance
See `AI_GUIDANCE.md` for rules on extending this project with AI agents.
