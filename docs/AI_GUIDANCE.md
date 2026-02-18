# AI Guidance for AI Interviewer Project

## Context
This project is an AI-powered Mock Interviewer built with **Flask**, **React**, and **SQLite**. It uses the **Gemini API** for generating questions and evaluating answers.

## Coding Standards
1.  **Backend (Python/Flask)**:
    *   Use `app.py` as the entry point.
    *   Models in `models.py` using **SQLAlchemy**.
    *   Type hinting is encouraged.
    *   **Always** validate API inputs.
2.  **Frontend (React)**:
    *   Use **Shadcn/UI** components in `src/components/ui`.
    *   Styling with **Tailwind CSS**.
    *   Use `axios` for API calls.
    *   **"Neon Glass" Aesthetic**: Maintain the dark, vibrant, glassmorphic design. Do not revert to flat/light designs.

## Testing
*   Run tests with `pytest`.
*   Ensure critical paths (upload -> generate -> evaluate) are covered.
*   Mock external APIs (Gemini) in tests where possible to avoid cost/flakiness.

## Future Development
*   **Database Migrations**: If models change, use `Flask-Migrate` (alembic).
*   **Security**: Do not commit `.env` files.
*   **Accessibility**: Ensure high contrast and keyboard navigation.

## Safety & Ethics
*   The AI evaluator acts as a "Critical Reviewer". Ensure prompts in `ask_and_evaluate.py` maintain a balance of strictness and constructiveness.
*   Avoid storing PII if not necessary.
