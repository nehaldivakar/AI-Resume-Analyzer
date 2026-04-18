# AI Interview Analyser - Run Instructions

## ✅ Status
- Backend: **Running on http://localhost:8000**
- Frontend: Ready to run

---

## 🚀 Quick Start

### **Run Both Backend & Frontend (Recommended)**

**Terminal 1 - Backend:**
```powershell
cd "c:\Users\nehal\OneDrive\Desktop\copy demo demo\AI Interview Analyser\backenddemo"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd "c:\Users\nehal\OneDrive\Desktop\copy demo demo\AI Interview Analyser\frontend UI UX"
python -m http.server 8001
```

**Then open in browser:** 
👉 **http://localhost:8001**

This will load the professional AI Interview Analyser UI with all features enabled!

---

## 📋 API Endpoints Available

- `GET /` - Health check
- `POST /analyze` - Analyze resume (upload PDF)
- `POST /question` - Get interview question
- `POST /evaluate` - Evaluate answer
- `POST /chat` - Chatbot conversation

---

## 🔧 Fixed Issues

✅ Added missing config constants (BASE_SCORE, SKILL_WEIGHT, MAX_SCORE)
✅ Fixed incorrect data file paths in services
✅ Implemented missing `generate_question()` and `evaluate_answer()` functions
✅ Fixed data structure parsing in interview and chatbot services
✅ Updated requirements.txt with all necessary packages
✅ Fixed dependency conflicts (removed incompatible thinc version)

---

## 💾 Project Structure

```
backenddemo/
├── main.py                    # FastAPI app & routes
├── config.py                  # Configuration & constants
├── requirements.txt           # Python dependencies
├── services/
│   ├── resume_service.py      # PDF parsing
│   ├── skill_service.py       # Skill extraction
│   ├── feedback_service.py    # Resume feedback
│   ├── interview_service.py   # Interview Q&A
│   ├── chatbot_service.py     # Chatbot AI
│   └── utils/                 # Helper utilities
└── data/
    ├── skills.json            # Skill database
    ├── questions.json         # Interview questions
    └── chatbot_knowledge.json # Chatbot knowledge base
```

---

## 🎯 Features

- **Resume Analysis**: Upload PDF, extract skills, get feedback
- **Interview Practice**: Generate questions, evaluate answers
- **Chatbot Copilot**: AI-powered advice on resumes & interviews
- **Skill Detection**: Automatic skill extraction from resume text

---

## Notes

- Both backend and frontend use CORS enabled (frontend can call backend)
- Backend auto-reloads on file changes
- Frontend serves static HTML/CSS/JS files
