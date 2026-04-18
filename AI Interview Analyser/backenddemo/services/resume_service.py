# resume_service.py
"""
Advanced resume analysis service with skill detection and recommendations
"""

import pdfplumber
import json
import re
import io
import os
from typing import Dict, List, Tuple
from config import SKILLS_FILE


def parse_resume(file):
    """Extract text from uploaded PDF resume"""
    try:
        text = ""
        if isinstance(file, bytes):
            file = io.BytesIO(file)
        
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        text = text.strip()
        if not text:
            return "No text found in resume."
        
        return text
    except Exception as e:
        return f"Error parsing resume: {str(e)}"


def load_skills_database():
    """Load comprehensive skills database"""
    try:
        with open(SKILLS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def extract_years_of_experience(text: str) -> int:
    """Extract years of experience from resume text"""
    # Look for patterns like "X years", "X+ years", "X-Y years"
    patterns = [
        r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
        r'(?:total|overall)\s*(?:of\s*)?(\d+)\s*years?',
        r'(\d+)\s*year[s]?\s*(?:of\s*)?professional'
    ]
    
    max_years = 0
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            years = max([int(m) for m in matches])
            max_years = max(max_years, years)
    
    return max_years


def extract_skills_from_text(text: str) -> Dict:
    """
    Extract skills from resume text with categorization
    """
    skills_db = load_skills_database()
    
    detected_skills = {
        "programming_languages": [],
        "frameworks_libraries": [],
        "databases": [],
        "tools_devops": [],
        "soft_skills": [],
        "other": []
    }
    
    text_lower = text.lower()
    
    # Extract programming languages
    if "programming_languages" in skills_db:
        for lang, details in skills_db["programming_languages"].items():
            if lang.lower() in text_lower or lang.replace("_", " ").lower() in text_lower:
                detected_skills["programming_languages"].append({
                    "name": lang.replace("_", " ").title(),
                    "proficiency": "mentioned",
                    "confidence": 0.8
                })
    
    # Extract frameworks/libraries
    if "frameworks_libraries" in skills_db:
        for framework, details in skills_db["frameworks_libraries"].items():
            if framework.lower() in text_lower or framework.replace("_", " ").lower() in text_lower:
                detected_skills["frameworks_libraries"].append({
                    "name": framework.replace("_", " ").title(),
                    "category": details.get("category", "framework"),
                    "confidence": 0.85
                })
    
    # Extract databases
    if "databases" in skills_db:
        for db, details in skills_db["databases"].items():
            if db.lower() in text_lower or db.replace("_", " ").lower() in text_lower:
                detected_skills["databases"].append({
                    "name": db.replace("_", " ").title(),
                    "type": details.get("type", "database"),
                    "confidence": 0.85
                })
    
    # Extract tools/devops
    if "tools_devops" in skills_db:
        for tool, details in skills_db["tools_devops"].items():
            if tool.lower() in text_lower or tool.replace("_", " ").lower() in text_lower:
                detected_skills["tools_devops"].append({
                    "name": tool.replace("_", " ").title(),
                    "category": details.get("category", "tool"),
                    "confidence": 0.8
                })
    
    # Extract soft skills
    if isinstance(skills_db.get("soft_skills"), list):
        for skill_obj in skills_db["soft_skills"]:
            skill_name = skill_obj.get("name", "")
            if skill_name.lower() in text_lower:
                detected_skills["soft_skills"].append({
                    "name": skill_name,
                    "confidence": 0.7
                })
    
    return detected_skills


def identify_job_role(skills: Dict, text: str) -> str:
    """Identify job role based on extracted skills"""
    skills_db = load_skills_database()
    
    text_lower = text.lower()
    
    # Count skills for each job role
    role_scores = {}
    
    if "job_roles" in skills_db:
        for role, role_details in skills_db["job_roles"].items():
            score = 0
            required_skills = role_details.get("required_skills", {})
            
            # Check all skill categories
            for category in ["core", "languages", "frameworks", "databases", "tools"]:
                if category in required_skills:
                    for skill in required_skills[category]:
                        if skill.lower() in text_lower:
                            score += 1
            
            if score > 0:
                role_scores[role] = score
    
    # Find the role with highest score
    if role_scores:
        best_role = max(role_scores, key=role_scores.get)
        return best_role
    
    return "software_engineer"  # Default


def get_skill_level_assessment(skills: Dict, years_of_experience: int) -> str:
    """Assess skill level based on number of skills and experience"""
    total_skills = sum(len(category_skills) for category_skills in skills.values())
    
    if years_of_experience >= 7 and total_skills >= 15:
        return "advanced"
    elif years_of_experience >= 3 and total_skills >= 10:
        return "intermediate"
    elif total_skills >= 5:
        return "beginner"
    else:
        return "beginner"


def identify_missing_skills(detected_skills: Dict, job_role: str, skill_level: str) -> List[Dict]:
    """Identify missing skills based on job role"""
    skills_db = load_skills_database()
    
    missing_skills = []
    
    if "job_roles" in skills_db and job_role in skills_db["job_roles"]:
        role_details = skills_db["job_roles"][job_role]
        
        # Get required skills for this level
        required_for_level = role_details.get(f"{skill_level}_skills", [])
        
        # Flatten detected skills
        all_detected = []
        for category in detected_skills.values():
            for skill in category:
                if isinstance(skill, dict):
                    all_detected.append(skill.get("name", "").lower())
                else:
                    all_detected.append(str(skill).lower())
        
        # Find missing skills
        for skill in required_for_level:
            if skill.lower() not in all_detected:
                missing_skills.append({
                    "skill": skill,
                    "reason": f"Important for {skill_level} {job_role}",
                    "priority": "high"
                })
    
    return missing_skills


def get_skill_recommendations(detected_skills: Dict, job_role: str, skill_level: str) -> List[Dict]:
    """Get skill recommendations for career growth"""
    skills_db = load_skills_database()
    
    recommendations = []
    
    if "job_roles" in skills_db and job_role in skills_db["job_roles"]:
        role_details = skills_db["job_roles"][job_role]
        
        # Suggest next level
        if skill_level == "beginner":
            next_level = "intermediate"
        elif skill_level == "intermediate":
            next_level = "advanced"
        else:
            next_level = "advanced"
        
        next_skills = role_details.get(f"{next_level}_skills", [])
        
        # Flatten detected skills
        all_detected = []
        for category in detected_skills.values():
            for skill in category:
                if isinstance(skill, dict):
                    all_detected.append(skill.get("name", "").lower())
                else:
                    all_detected.append(str(skill).lower())
        
        # Recommend skills to develop
        for skill in next_skills:
            if skill.lower() not in all_detected:
                recommendations.append({
                    "skill": skill,
                    "reason": f"To progress to {next_level} level",
                    "priority": "medium",
                    "estimated_learning_hours": 40
                })
    
    return recommendations


def calculate_resume_score(detected_skills: Dict, years_of_experience: int, job_role: str, skill_level: str) -> int:
    """Calculate overall resume score"""
    score = 50
    
    # Add points for each skill category
    score += min(len(detected_skills.get("programming_languages", [])) * 3, 15)
    score += min(len(detected_skills.get("frameworks_libraries", [])) * 2, 15)
    score += min(len(detected_skills.get("databases", [])) * 2, 10)
    score += min(len(detected_skills.get("tools_devops", [])) * 1.5, 10)
    
    # Add points for experience
    if years_of_experience >= 5:
        score += 10
    elif years_of_experience >= 3:
        score += 5
    
    # Adjust based on skill level match
    if skill_level == "advanced":
        score += 10
    elif skill_level == "intermediate":
        score += 5
    
    return min(score, 100)


def analyze_resume(file, job_role: str = None) -> Dict:
    """
    Comprehensive resume analysis with skills, recommendations, and scoring
    """
    # Parse PDF
    text = parse_resume(file)
    
    if text.startswith("Error") or text.startswith("No text"):
        return {"error": text}
    
    # Extract skills
    extracted_skills = extract_skills_from_text(text)
    
    # Extract experience
    years_exp = extract_years_of_experience(text)
    
    # Identify job role
    if not job_role:
        job_role = identify_job_role(extracted_skills, text)
    
    # Assess skill level
    skill_level = get_skill_level_assessment(extracted_skills, years_exp)
    
    # Identify missing skills
    missing_skills = identify_missing_skills(extracted_skills, job_role, skill_level)
    
    # Get recommendations
    recommendations = get_skill_recommendations(extracted_skills, job_role, skill_level)
    
    # Calculate score
    score = calculate_resume_score(extracted_skills, years_exp, job_role, skill_level)
    
    return {
        "score": score,
        "job_role": job_role,
        "skill_level": skill_level,
        "years_of_experience": years_exp,
        "extracted_skills": extracted_skills,
        "missing_skills": missing_skills,
        "recommended_skills": recommendations,
        "summary": f"You have {years_exp} years of experience in {job_role.replace('_', ' ').title()} role with {skill_level} level skills.",
        "next_steps": [
            f"Learn the missing skills: {', '.join([s['skill'] for s in missing_skills[:3]])}",
            "Build projects to strengthen your skills",
            "Practice interview questions for your role",
            "Stay updated with latest technologies in your field"
        ],
        "career_path": f"Progress from {skill_level} to {'advanced' if skill_level != 'advanced' else 'expert'} level"
    }