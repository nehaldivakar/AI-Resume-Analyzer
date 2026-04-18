# config.py

import os

# --------------------------
# BASE PATHS
# --------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

# Ensure folders exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --------------------------
# FILE PATHS
# --------------------------
SKILLS_FILE = os.path.join(DATA_DIR, "skills.json")
QUESTIONS_FILE = os.path.join(DATA_DIR, "questions.json")
CHATBOT_FILE = os.path.join(DATA_DIR, "chatbot_knowledge.json")

# --------------------------
# APP SETTINGS
# --------------------------
APP_NAME = "AI Interview Copilot"
VERSION = "1.0.0"

# --------------------------
# FEEDBACK SCORING
# --------------------------
BASE_SCORE = 50
SKILL_WEIGHT = 5
MAX_SCORE = 100

# --------------------------
# API SETTINGS
# --------------------------
API_HOST = "127.0.0.1"
API_PORT = 8000

# --------------------------
# RESUME ANALYSIS SETTINGS
# --------------------------
MAX_FILE_SIZE_MB = 5   # limit resume size
MIN_SKILLS_THRESHOLD = 3

# --------------------------
# INTERVIEW SETTINGS
# --------------------------
DEFAULT_ROLE = "software"
DEFAULT_LEVEL = "beginner"

# --------------------------
# CHATBOT SETTINGS
# --------------------------
MAX_CHAT_LENGTH = 500   # limit message size

# --------------------------
# SCORING SETTINGS
# --------------------------
BASE_SCORE = 50
SKILL_WEIGHT = 5
MAX_SCORE = 100