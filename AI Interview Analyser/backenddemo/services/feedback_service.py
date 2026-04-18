# feedback_service.py

from config import BASE_SCORE, SKILL_WEIGHT, MAX_SCORE


def detect_experience(text):
    """
    Simple experience detection from resume text
    """
    text = text.lower()

    if "intern" in text or "internship" in text:
        return "Beginner"

    if "2 years" in text or "3 years" in text or "experience" in text:
        return "Intermediate"

    if "5 years" in text or "senior" in text:
        return "Advanced"

    return "Beginner"


def generate_suggestions(text, skills):
    """
    Generate improvement suggestions
    """
    text = text.lower()
    suggestions = []

    if len(skills) < 5:
        suggestions.append("Try adding more technical skills relevant to your role.")

    if "project" not in text:
        suggestions.append("Add project experience to strengthen your resume.")

    if "%" not in text:
        suggestions.append("Include measurable achievements (ex: improved performance by 30%).")

    if "github" not in text:
        suggestions.append("Add a GitHub profile link showcasing your projects.")

    if "linkedin" not in text:
        suggestions.append("Include your LinkedIn profile.")

    if not suggestions:
        suggestions.append("Your resume looks strong. Keep refining your projects and achievements.")

    return suggestions


def generate_feedback(text, skills):
    """
    Main feedback engine
    """

    # Calculate score
    score = BASE_SCORE + (len(skills) * SKILL_WEIGHT)

    if score > MAX_SCORE:
        score = MAX_SCORE

    # Detect experience level
    experience = detect_experience(text)

    # Generate suggestions
    suggestions = generate_suggestions(text, skills)

    return {
        "score": score,
        "experience": experience,
        "suggestions": suggestions
    }