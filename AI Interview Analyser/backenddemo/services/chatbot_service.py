# chatbot_service.py

import json
import random
from config import CHATBOT_FILE

DATA_PATH = CHATBOT_FILE

try:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        KNOWLEDGE = json.load(f)
except:
    KNOWLEDGE = {
        "resume_tips": [{"answer": "Use a clean, professional layout for your resume."}],
        "interview_tips": [{"answer": "Practice coding problems and review data structures."}],
        "general": [{"answer": "I'm your AI Interview Copilot. How can I help?"}]
    }


def detect_intent(message: str):
    """
    Detect user intent from message
    """
    message = message.lower()

    if any(word in message for word in ["resume", "cv"]):
        return "resume"

    if any(word in message for word in ["interview", "mock interview"]):
        return "interview"

    if any(word in message for word in ["python", "java", "javascript", "coding"]):
        return "coding"

    if any(word in message for word in ["project", "portfolio"]):
        return "projects"

    if any(word in message for word in ["hr", "behavioral"]):
        return "hr"

    if any(word in message for word in ["skill", "skills"]):
        return "skills"

    return "general"


def chatbot_reply(message: str):
    """
    Generate chatbot reply
    """

    intent = detect_intent(message)

    # Check knowledge base
    if intent in KNOWLEDGE:
        responses = KNOWLEDGE[intent]
        if isinstance(responses, list) and len(responses) > 0:
            item = random.choice(responses)
            if isinstance(item, dict) and "answer" in item:
                return item["answer"]
            elif isinstance(item, str):
                return item

    # Default responses
    general_responses = [
        "I'm your AI Interview Copilot 🤖. Ask me about resumes, interviews, or skills.",
        "I can help you prepare for interviews, improve your resume, and practice coding questions.",
        "Try asking things like 'How to improve my resume?' or 'Give Python interview tips'."
    ]

    return random.choice(general_responses)