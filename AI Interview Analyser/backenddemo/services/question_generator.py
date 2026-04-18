# question_generator.py
"""
Dynamic question generation using Ollama LLM
Generates interview questions based on knowledge_base.json and role/language/level
"""

import json
import requests
from typing import List, Dict
import os
from config import DATA_DIR

KNOWLEDGE_BASE_PATH = os.path.join(DATA_DIR, "knowledge_base.json")
OLLAMA_API = "http://localhost:11434/api/generate"


def load_knowledge_base() -> Dict:
    """Load the knowledge base"""
    try:
        with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def generate_question_prompt(role: str, language: str, level: str, question_num: int = 1) -> str:
    """
    Build the prompt for Ollama to generate interview questions
    """
    knowledge_base = load_knowledge_base()
    
    # Get the knowledge for this role/language/level
    role_data = knowledge_base.get(role, {})
    lang_data = role_data.get(language, {})
    level_data = lang_data.get(level, {})
    
    topics = ", ".join(level_data.get("topics", []))
    keywords = ", ".join(level_data.get("keywords", []))
    concepts = ", ".join(level_data.get("concepts", []))
    
    prompt = f"""You are an expert technical interviewer for {role} positions.
Generate a technical interview question about {language} programming at {level} level.

Focus Areas:
- Topics: {topics}
- Keywords: {keywords}
- Concepts: {concepts}

Requirements:
1. Question should be clear and specific
2. Suitable for {level} difficulty level
3. Can be answered in 2-5 minutes
4. Should test practical knowledge
5. Not a basic yes/no question

Generate ONLY the question text, nothing else:"""

    return prompt


def generate_question(role: str, language: str, level: str) -> Dict:
    """
    Generate a question using Ollama
    """
    try:
        prompt = generate_question_prompt(role, language, level)
        print(f"[OLLAMA] Requesting question for {role}/{language}/{level}")
        
        # Call Ollama API with shorter timeout and longer stream timeout
        response = requests.post(
            OLLAMA_API,
            json={
                "model": "mistral",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7,
                "top_p": 0.9,
            },
            timeout=120  # Increased to 120 seconds for first generation
        )
        print(f"[OLLAMA] Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            question_text = result.get("response", "").strip()
            
            return {
                "type": "descriptive",
                "question": question_text,
                "topic": "generated",
                "hints": generate_hints(question_text, language),
                "generated": True
            }
        else:
            return {"error": f"Ollama API error: {response.status_code}"}
    
    except requests.exceptions.ConnectionError:
        return {
            "error": "Ollama is not running. Start it with: ollama run mistral"
        }
    except Exception as e:
        return {"error": f"Question generation failed: {str(e)}"}


def generate_hints(question: str, language: str) -> List[str]:
    """
    Generate hints based on the question using simple keyword extraction
    """
    hints = []
    
    # Common programming keywords to extract hints from
    hint_keywords = {
        "python": ["variables", "functions", "classes", "modules", "data types", "libraries", "frameworks"],
        "javascript": ["async", "promises", "DOM", "callbacks", "events", "modules", "frameworks"],
        "java": ["OOP", "collections", "streams", "exceptions", "multithreading", "annotations"],
        "cpp": ["pointers", "memory", "templates", "STL", "performance", "concurrency"],
        "csharp": ["LINQ", "async/await", "delegates", "events", "reflection", ".NET Framework"],
        "go": ["goroutines", "channels", "interfaces", "error handling", "packages"],
        "rust": ["ownership", "borrowing", "traits", "lifetime", "safety", "concurrency"],
        "r": ["data frames", "dplyr", "ggplot2", "statistical analysis", "packages"],
        "sql": ["queries", "joins", "optimization", "indexing", "aggregation"],
        "bash": ["scripting", "automation", "file operations", "system administration"]
    }
    
    lang_hints = hint_keywords.get(language, [])
    
    # Extract relevant hints from the question
    for hint in lang_hints:
        if hint.lower() in question.lower():
            hints.append(hint)
    
    # If we found hints, return them; otherwise return generic language hints
    if len(hints) >= 2:
        return hints[:3]
    else:
        return lang_hints[:3]


def generate_batch_questions(role: str, language: str, level: str, count: int = 10) -> List[Dict]:
    """
    Generate a batch of questions
    """
    questions = []
    for i in range(count):
        question = generate_question(role, language, level)
        if "error" not in question:
            questions.append(question)
    
    return questions


if __name__ == "__main__":
    # Test the generator
    q = generate_question("software_engineer", "python", "beginner")
    print(json.dumps(q, indent=2))
