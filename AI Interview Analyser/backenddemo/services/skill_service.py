# skill_service.py

import json
import re
from config import SKILLS_FILE


# --------------------------
# LOAD SKILLS DATABASE
# --------------------------
try:
    with open(SKILLS_FILE, "r") as f:
        SKILLS_DB = json.load(f)
except:
    SKILLS_DB = {
        "languages": ["python", "java", "c", "c++", "javascript"],
        "frameworks": ["react", "django", "flask", "fastapi", "node"],
        "tools": ["git", "docker", "aws", "linux"],
        "domains": ["machine learning", "data science", "web development"]
    }


# --------------------------
# CLEAN TEXT
# --------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return text


# --------------------------
# EXTRACT SKILLS
# --------------------------
def extract_skills(text):
    """
    Extract skills from resume text
    """
    text = clean_text(text)

    found_skills = set()

    for category in SKILLS_DB:
        for skill in SKILLS_DB[category]:
            if skill in text:
                found_skills.add(skill)

    return sorted(list(found_skills))


# --------------------------
# ADVANCED MATCH (BONUS)
# --------------------------
def extract_skills_advanced(text):
    """
    Slightly smarter version using word matching
    """
    text = clean_text(text)
    words = text.split()

    found = set()

    for category in SKILLS_DB:
        for skill in SKILLS_DB[category]:
            skill_words = skill.split()

            # Check multi-word skills like "machine learning"
            if all(word in words for word in skill_words):
                found.add(skill)

    return sorted(list(found))