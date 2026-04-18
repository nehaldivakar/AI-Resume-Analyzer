# schema.py

from pydantic import BaseModel
from typing import List, Optional, Dict


# --------------------------
# JOB ROLE SELECTION
# --------------------------
class JobRoleRequest(BaseModel):
    role: str
    level: str  # beginner, intermediate, advanced
    languages: Optional[List[str]] = ["python"]


class JobRoleResponse(BaseModel):
    role: str
    level: str
    description: str
    languages: List[str]


# --------------------------
# RESUME ANALYSIS RESPONSE
# --------------------------
class SkillDetail(BaseModel):
    name: str
    proficiency: str
    category: str


class ResumeResponse(BaseModel):
    score: int
    extracted_skills: List[SkillDetail]
    experience: str
    years_of_experience: int
    missing_skills: List[Dict[str, str]]  # {"skill": "name", "reason": "why missing"}
    recommended_skills: List[Dict[str, str]]  # {"skill": "name", "reason": "why needed"}
    suggestions: List[str]
    summary: str


# --------------------------
# RESUME DESCRIPTOR REQUEST
# --------------------------
class ResumeDescriptorRequest(BaseModel):
    job_title: str
    description: str
    job_role: str


# --------------------------
# QUESTION REQUEST
# --------------------------
class QuestionRequest(BaseModel):
    role: str
    level: str  # beginner, intermediate, advanced
    language: Optional[str] = "python"
    session_id: Optional[str] = None


# --------------------------
# QUESTION RESPONSE
# --------------------------
class QuestionResponse(BaseModel):
    session_id: str
    question: str
    question_type: str  # mcq, descriptive, coding
    difficulty: str
    topic: str
    hints: Optional[List[str]] = None


# --------------------------
# ANSWER EVALUATION REQUEST
# --------------------------
class EvaluationRequest(BaseModel):
    question: str
    answer: str
    question_type: str
    job_role: str
    language: Optional[str] = None


# --------------------------
# NLP EVALUATION RESULT
# --------------------------
class EvaluationResult(BaseModel):
    score: int  # 0-100
    confidence: float  # 0-1
    feedback: str
    improvements: List[str]
    keywords_found: List[str]
    keywords_missing: List[str]
    rating: str  # poor, fair, good, excellent


# --------------------------
# INTERVIEW SESSION RESPONSE
# --------------------------
class InterviewSessionResponse(BaseModel):
    session_id: str
    job_role: str
    level: str
    total_questions: int
    current_question_number: int
    progress: float  # 0-100


# --------------------------
# INTERVIEW COMPLETION RESPONSE
# --------------------------
class InterviewCompletionResponse(BaseModel):
    completed: bool
    session_id: str
    overall_score: int
    ratings_by_category: Dict[str, int]
    feedback: str
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    time_taken: int  # in seconds


# --------------------------
# CHAT REQUEST
# --------------------------
class ChatRequest(BaseModel):
    message: str


# --------------------------
# CHAT RESPONSE
# --------------------------
class ChatResponse(BaseModel):
    reply: str