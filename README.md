# 🤖 AI Interviewer

> **Ace your next interview with AI-powered personalized practice!** 🚀

The **AI Interviewer** is an intelligent application designed to help you prepare for technical interviews. It analyzes your resume, generates tailored questions, and provides real-time feedback on your answers, simulating a real interview experience.

---

## 📂 Project Structure

This repository is organized for clarity and scalability:

- 🐍 **`backend/`**: The core Python/Flask application. Handles resume parsing, AI logic, and interview flow.
- 🎨 **`frontend/`**: The user interface (React/Vite) for a seamless experience.
- 📚 **`docs/`**: Detailed documentation, architecture guides, and setup instructions.
- 🧪 **`samples/`**: Example resumes and data for testing.

---

## 🚀 Getting Started

Follow these simple steps to get the project up and running!

### 1️⃣ Backend Setup (Python)

Navigate to the backend directory and set up your environment:

```bash
cd backend

# Create a virtual environment (Recommended)
python -m venv venv

# Activate the virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Run the Backend:**

You can run the application in two modes:

- **API Server (Flask)**:
  ```bash
  python app.py
  ```
  _Running on http://localhost:8000_

- **Interactive CLI**:
  ```bash
  python main.py
  ```

### 2️⃣ Frontend Setup (React)

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```
_Open your browser at http://localhost:5173_

---

## ✨ Key Features

- **📄 Smart Resume Analysis**: Upload your PDF/DOCX resume, and our AI extracts key skills and experiences.
- **❓ Dynamic Question Generation**: distinct questions generated based specifically on *your* profile.
- **🗣️ Real-time Feedback**: Receive instant evaluations on your answers:
    - ✅ **Correctness**: how accurate your answer is.
    - 🎯 **Specificity**: how detailed your examples are.
    - 💼 **Ownership**: how well you communicate your personal impact.
- **🎙️ Mock Interview Mode**: Simulate a full interview session from start to finish.

---

## 📚 Documentation

Dive deeper into how it works:

- [🏗️ Architecture Overview](docs/ARCHITECTURE.md)
- [⚡ Quickstart Guide](docs/QUICKSTART.md)
- [🔄 System Updates](docs/SYSTEM_UPDATE.md)

---

## 🛠️ Built With

- **Python** (Flask, PDFMiner, OpenAI/LangChain)
- **React** (Vite, TailwindCSS)
- **SQLite** (Data storage)

---

_Made with ❤️ for developers, by developers._
