# interview_service.py
"""
Advanced interview service with NLP-based evaluation and job role support
Uses Ollama LLM for dynamic question generation with static questions as fallback
"""

import json
import random
import time
from typing import Dict, List, Optional
from config import QUESTIONS_FILE
from services.nlp_evaluation_service import evaluate_answer as nlp_evaluate_answer
from services.question_generator import generate_question

DATA_PATH = QUESTIONS_FILE

# In-memory session storage
sessions = {}


def load_questions_by_role_language(job_role: str = "software_engineer", language: str = "python", level: str = "beginner"):
    """
    Load questions specific to job role and programming language
    """
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        questions_list = []
        
        # Navigate the nested structure: role -> language -> level -> questions
        if job_role in data and isinstance(data[job_role], dict):
            if language in data[job_role] and isinstance(data[job_role][language], dict):
                if level in data[job_role][language]:
                    questions_list = data[job_role][language][level]
        
        return questions_list if questions_list else []
    except Exception as e:
        print(f"Error loading questions: {e}")
        return []


def get_available_roles():
    """Get all available job roles including those that can be generated via Ollama"""
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        roles = list(data.keys())
        # Also add roles that can be generated via Ollama
        ollama_roles = ["frontend_developer", "backend_developer", "data_scientist", "devops_engineer", "full_stack_developer"]
        for role in ollama_roles:
            if role not in roles:
                roles.append(role)
        return roles
    except:
        return ["software_engineer", "frontend_developer", "backend_developer", "data_scientist", "devops_engineer", "full_stack_developer"]


def get_available_languages(job_role: str):
    """Get available languages for a specific job role"""
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if job_role in data:
            return list(data[job_role].keys())
        
        # For roles without static questions, provide common languages
        common_languages = ["python", "javascript", "java", "cpp", "csharp", "go", "rust", "sql"]
        return common_languages
    except:
        common_languages = ["python", "javascript", "java", "cpp", "csharp", "go", "rust", "sql"]
        return common_languages


def get_available_levels(job_role: str, language: str):
    """Get available difficulty levels for a role/language combo"""
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if job_role in data and language in data[job_role]:
            return list(data[job_role][language].keys())
        
        # For roles without static questions, provide standard levels
        return ["beginner", "intermediate", "advanced"]
    except:
        return ["beginner", "intermediate", "advanced"]


def generate_questions_ollama(job_role: str, language: str, level: str, count: int = 10) -> List[Dict]:
    """
    Generate questions using Ollama for roles without static questions
    """
    questions = []
    print(f"[OLLAMA] Generating {count} questions for {job_role}/{language}/{level}")
    
    for i in range(count):
        result = generate_question(job_role, language, level)
        
        if "error" in result:
            print(f"[OLLAMA] Error generating question {i+1}: {result['error']}")
            # If we get an error, return what we have so far
            if questions:
                return questions
            else:
                return []
        
        # Format the result as a question object
        question_obj = {
            "question": result.get("question", ""),
            "type": result.get("type", "descriptive"),
            "topic": result.get("topic", "generated"),
            "hints": result.get("hints", []),
            "generated": True
        }
        questions.append(question_obj)
        print(f"[OLLAMA] Generated question {i+1}/{count}")
    
    return questions


def start_interview(job_role: str = "software_engineer", language: str = "python", level: str = "beginner", num_questions: int = 10):
    """
    Start a new interview session with role and language-specific questions.
    Uses Ollama for dynamic generation if static questions not available.
    """
    # Try loading static questions first
    questions_list = load_questions_by_role_language(job_role, language, level)
    
    # If no static questions, generate using Ollama
    if not questions_list:
        print(f"[INTERVIEW] No static questions for {job_role}/{language}/{level}, generating with Ollama...")
        questions_list = generate_questions_ollama(job_role, language, level, num_questions)
        
        if not questions_list:
            return {
                "error": f"Cannot generate questions: Failed to generate questions for {job_role}/{language}/{level}. Make sure Ollama is running with: ollama serve"
            }
    
    # Randomize questions
    random.shuffle(questions_list)
    
    # Generate unique session ID
    session_id = str(random.randint(100000, 999999))
    
    # Create session
    sessions[session_id] = {
        "job_role": job_role,
        "language": language,
        "level": level,
        "questions": questions_list[:num_questions],
        "current": 0,
        "answers": [],
        "scores": [],
        "start_time": time.time(),
        "question_details": []
    }
    
    # Get first question
    first_question = questions_list[0]
    
    return {
        "session_id": session_id,
        "job_role": job_role,
        "language": language,
        "level": level,
        "total_questions": len(sessions[session_id]["questions"]),
        "question_number": 1,
        "question": first_question.get("question", ""),
        "question_type": first_question.get("type", "descriptive"),
        "topic": first_question.get("topic", ""),
        "hints": first_question.get("hints", [])
    }


def submit_answer(session_id: str, answer: str):
    """
    Submit and evaluate answer for current question
    """
    if session_id not in sessions:
        return {"error": "Invalid session ID"}
    
    session = sessions[session_id]
    
    if session["current"] >= len(session["questions"]):
        return {"error": "Interview already completed"}
    
    # Get current question
    current_question = session["questions"][session["current"]]
    
    # Evaluate answer using NLP
    evaluation = nlp_evaluate_answer(
        question=current_question.get("question", ""),
        answer=answer,
        job_role=session["job_role"],
        level=session["level"],
        language=session["language"]
    )
    
    # Store answer and evaluation
    session["answers"].append(answer)
    session["scores"].append(evaluation["score"])
    session["question_details"].append({
        "question": current_question.get("question", ""),
        "type": current_question.get("type", "descriptive"),
        "answer": answer,
        "score": evaluation["score"],
        "rating": evaluation["rating"],
        "feedback": evaluation["feedback"]
    })
    
    session["current"] += 1
    
    # Check if interview is complete
    if session["current"] >= len(session["questions"]):
        return finish_interview(session_id)
    
    # Get next question
    next_question = session["questions"][session["current"]]
    
    return {
        "completed": False,
        "answer_evaluation": {
            "score": evaluation["score"],
            "rating": evaluation["rating"],
            "feedback": evaluation["feedback"],
            "improvements": evaluation["improvements"],
            "keywords_found": evaluation["keywords_found"],
            "keywords_missing": evaluation["keywords_missing"],
            "copy_warning": evaluation.get("copy_warning")
        },
        "progress": {
            "current_question": session["current"] + 1,
            "total_questions": len(session["questions"]),
            "progress_percentage": int((session["current"] / len(session["questions"])) * 100),
            "average_score": int(sum(session["scores"]) / len(session["scores"]))
        },
        "next_question": {
            "question": next_question.get("question", ""),
            "question_type": next_question.get("type", "descriptive"),
            "topic": next_question.get("topic", ""),
            "hints": next_question.get("hints", [])
        }
    }


def finish_interview(session_id: str) -> Dict:
    """
    Finish interview and generate comprehensive report
    """
    session = sessions.get(session_id)
    
    if not session:
        return {"error": "Session not found"}
    
    # Calculate scores
    scores = session["scores"]
    total_questions = len(session["questions"])
    
    if not scores:
        overall_score = 0
    else:
        overall_score = round(sum(scores) / len(scores), 1)
    
    # Categorize scores (0-10 scale)
    excellent_count = sum(1 for s in scores if s >= 8.5)
    good_count = sum(1 for s in scores if 7.0 <= s < 8.5)
    fair_count = sum(1 for s in scores if 5.5 <= s < 7.0)
    poor_count = sum(1 for s in scores if s < 5.5)
    
    # Generate strengths and weaknesses
    strengths = []
    weaknesses = []
    recommendations = []
    
    for detail in session["question_details"]:
        if detail["rating"] in ["excellent", "good"]:
            topic = detail.get("topic", "").replace("_", " ").title()
            if topic:
                strengths.append(f"Strong understanding of {topic}")
        else:
            topic = detail.get("topic", "").replace("_", " ").title()
            if topic:
                weaknesses.append(f"Needs improvement in {topic}")
    
    # Generate recommendations based on performance (0-10 scale)
    if overall_score >= 8.5:
        recommendations.append("Excellent performance! You are well-prepared for interviews.")
        recommendations.append("Consider taking on more challenging technical problems.")
        recommendations.append("You would be a great fit for senior-level positions.")
    elif overall_score >= 7.0:
        recommendations.append("Good interview performance. You have solid fundamentals.")
        recommendations.append(f"Focus on improving weak areas like: {', '.join([w.split()[-1] for w in weaknesses[:2]]) if weaknesses else 'advanced topics'}")
        recommendations.append("Practice system design and architectural patterns.")
    elif overall_score >= 5.5:
        recommendations.append("Fair performance. You have basic understanding.")
        recommendations.append("Dedicate time to strengthen your core concepts.")
        recommendations.append("Practice more coding problems and system design.")
    else:
        recommendations.append("Needs significant improvement.")
        recommendations.append("Review fundamental concepts and practice regularly.")
        recommendations.append("Consider taking online courses to strengthen your skills.")
    
    # Calculate time taken
    time_taken = int(time.time() - session["start_time"])
    
    # Prepare comprehensive report
    report = {
        "completed": True,
        "session_id": session_id,
        "interview_metadata": {
            "job_role": session["job_role"],
            "level": session["level"],
            "language": session["language"],
            "total_questions": total_questions,
            "time_taken_seconds": time_taken,
            "time_taken_formatted": f"{time_taken // 60}m {time_taken % 60}s"
        },
        "overall_score": overall_score,
        "score_breakdown": {
            "excellent": {"count": excellent_count, "percentage": int((excellent_count / total_questions) * 100) if total_questions > 0 else 0},
            "good": {"count": good_count, "percentage": int((good_count / total_questions) * 100) if total_questions > 0 else 0},
            "fair": {"count": fair_count, "percentage": int((fair_count / total_questions) * 100) if total_questions > 0 else 0},
            "poor": {"count": poor_count, "percentage": int((poor_count / total_questions) * 100) if total_questions > 0 else 0}
        },
        "performance_summary": [
            f"You answered {total_questions} questions",
            f"Your average score: {overall_score}/10",
            f"Time taken: {time_taken // 60}m {time_taken % 60}s",
            f"Performance: {['Poor', 'Fair', 'Good', 'Excellent'][min(3, int(overall_score // 3))]}"
        ],
        "strengths": list(set(strengths))[:5],  # Remove duplicates, limit to 5
        "weaknesses": list(set(weaknesses))[:5],
        "recommendations": recommendations,
        "detailed_answers": session["question_details"],
        "next_steps": [
            "Review areas where you scored below 5.5/10",
            "Practice more questions in weak topics",
            "Study system design patterns",
            "Work on real-world projects to gain practical experience"
        ]
    }
    
    # Cleanup session
    del sessions[session_id]
    
    return report


def get_session_status(session_id: str) -> Dict:
    """Get current status of an interview session"""
    if session_id not in sessions:
        return {"error": "Session not found"}
    
    session = sessions[session_id]
    return {
        "session_id": session_id,
        "job_role": session["job_role"],
        "language": session["language"],
        "level": session["level"],
        "current_question": session["current"] + 1,
        "total_questions": len(session["questions"]),
        "score_so_far": round(sum(session["scores"]) / len(session["scores"]), 1) if session["scores"] else 0
    }
