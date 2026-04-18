from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import io

# Import services
from services.resume_service import analyze_resume
from services.interview_service import (
    start_interview, 
    submit_answer,
    finish_interview,
    get_session_status,
    get_available_roles,
    get_available_languages,
    get_available_levels
)
from services.job_description_service import analyze_job_description
from services.chatbot_service import chatbot_reply
from models.schema import (
    ResumeDescriptorRequest,
    QuestionRequest,
    EvaluationRequest,
    JobRoleRequest
)

app = FastAPI(
    title="AI Interview Analyser",
    description="Advanced AI-powered interview preparation and resume analysis",
    version="2.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------
# ROOT & HEALTH CHECK
# --------------------------
@app.get("/")
def home():
    return {
        "message": "AI Interview Analyser API Running 🚀",
        "version": "2.0.0",
        "features": [
            "Advanced Resume Analysis",
            "NLP-based Interview Questions",
            "Intelligent Answer Evaluation",
            "Skill Gap Analysis",
            "Job Role-based Questions",
            "Multi-language Support",
            "Interactive Chatbot"
        ]
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Interview Analyser API"
    }

# --------------------------
# JOB ROLES & LANGUAGES
# --------------------------
@app.get("/interview/roles")
def get_roles():
    """Get all available job roles"""
    roles = get_available_roles()
    return {
        "roles": roles,
        "count": len(roles)
    }

@app.get("/interview/languages/{job_role}")
def get_languages(job_role: str):
    """Get available languages for a specific job role"""
    languages = get_available_languages(job_role)
    return {
        "job_role": job_role,
        "languages": languages,
        "count": len(languages)
    }

@app.get("/interview/levels/{job_role}/{language}")
def get_levels(job_role: str, language: str):
    """Get available difficulty levels for a role/language combo"""
    levels = get_available_levels(job_role, language)
    return {
        "job_role": job_role,
        "language": language,
        "levels": levels,
        "count": len(levels)
    }

# --------------------------
# RESUME ANALYSIS (ADVANCED)
# --------------------------
@app.post("/resume/analyze")
async def analyze_resume_endpoint(
    file: UploadFile = File(...),
    job_role: Optional[str] = None
):
    """
    Advanced resume analysis with:
    - Skill extraction and categorization
    - Job role identification
    - Missing skills detection
    - Skill recommendations
    - Experience calculation
    """
    try:
        content = await file.read()
        result = analyze_resume(
            io.BytesIO(content),
            job_role=job_role
        )
        return result
    except Exception as e:
        return {"error": str(e)}

@app.post("/resume/describe")
async def analyze_from_description(request: ResumeDescriptorRequest):
    """
    Analyze resume/job description and identify:
    - Required skills
    - Missing skills  
    - Recommended skills to develop
    """
    try:
        # This would process text description instead of PDF
        return {
            "job_title": request.job_title,
            "job_role": request.job_role,
            "message": "Text-based analysis would be implemented here"
        }
    except Exception as e:
        return {"error": str(e)}

# --------------------------
# INTERVIEW SESSIONS
# --------------------------
@app.post("/interview/start")
async def start_interview_session(job_role_req: JobRoleRequest):
    """
    Start a new interview session with:
    - Selected job role
    - Difficulty level
    - Programming language
    - Customizable number of questions
    """
    try:
        result = start_interview(
            job_role=job_role_req.role,
            language=job_role_req.languages[0] if job_role_req.languages else "python",
            level=job_role_req.level,
            num_questions=20
        )
        return result
    except Exception as e:
        return {"error": str(e)}

@app.post("/interview/submit-answer")
async def submit_interview_answer(data: dict):
    """
    Submit answer for current question and get:
    - Answer evaluation with NLP
    - Score and feedback
    - Keywords analysis
    - Next question
    """
    try:
        session_id = data.get("session_id")
        answer = data.get("answer")
        
        result = submit_answer(session_id, answer)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/interview/status/{session_id}")
def get_interview_status(session_id: str):
    """Get current interview session status and progress"""
    try:
        result = get_session_status(session_id)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.post("/interview/finish/{session_id}")
def finish_interview_session(session_id: str):
    """
    Finish interview and get comprehensive report:
    - Overall score
    - Score breakdown by category
    - Strengths and weaknesses
    - Recommendations for improvement
    - Detailed answer analysis
    """
    try:
        result = finish_interview(session_id)
        return result
    except Exception as e:
        return {"error": str(e)}

# --------------------------
# SINGLE QUESTION GENERATION & EVALUATION (DISABLED - USE INTERVIEW FLOW INSTEAD)
# --------------------------
# Endpoints removed - use /interview/start and /interview/submit-answer instead

# --------------------------
# JOB DESCRIPTION ANALYSIS
# --------------------------
@app.post("/job-description/analyze")
async def analyze_job_desc(data: dict):
    """
    Analyze job description and extract:
    - Required skills
    - Missing skills based on user's resume
    - Skill gap analysis
    - Learning path recommendations
    - Match score with job requirements
    """
    try:
        job_description = data.get("job_description", "")
        user_skills = data.get("user_skills", [])
        job_role = data.get("job_role", "software_engineer")
        
        result = analyze_job_description(
            job_description=job_description,
            user_skills=user_skills,
            job_role=job_role
        )
        return result
    except Exception as e:
        return {"error": str(e)}

# --------------------------
# CHATBOT (AI COPILOT)
# --------------------------
@app.post("/chat")
async def chat_with_copilot(data: dict):
    """
    Interactive AI chatbot for:
    - Resume feedback and suggestions
    - Interview tips and strategies
    - Technical concept explanations
    - Career advice
    """
    try:
        message = data.get("message", "")
        
        reply = chatbot_reply(message)
        
        return {
            "message": message,
            "reply": reply
        }
    except Exception as e:
        return {"error": str(e)}

# --------------------------
# METRICS & ANALYTICS
# --------------------------
@app.get("/stats/interview-attempts")
def get_interview_stats():
    """Get interview attempt statistics (if tracking)"""
    return {
        "message": "Analytics tracking would be implemented here",
        "features": [
            "Interview completion rate",
            "Average scores by role",
            "Most attempted questions",
            "Performance trends"
        ]
    }

# End of routes

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)