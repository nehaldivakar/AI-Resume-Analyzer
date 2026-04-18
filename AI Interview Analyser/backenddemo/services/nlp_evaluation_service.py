# nlp_evaluation_service.py
"""
NLP-based evaluation service for interview answers
Uses advanced NLP techniques to evaluate answer quality
"""

import json
import re
from typing import Dict, List, Tuple
from textblob import TextBlob

# Try to import spaCy, fall back if not available
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = None

# Try to import sklearn
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    HAS_SKLEARN = True
except:
    HAS_SKLEARN = False


# Path to expected answers database - COMPREHENSIVE
EXPECTED_ANSWERS_DB = {
    "programming": {
        "python": {
            "beginner": {
                "variable|storage|create|declare": ["storage", "location", "store", "value", "data", "name", "assign", "memory"],
                "function|define|method|block": ["block", "code", "reusable", "return", "parameter", "argument", "define", "call", "execute"],
                "loop|repeat|iterate": ["repeat", "iteration", "condition", "until", "traverse", "for", "while", "each", "element"],
                "list|array|collection": ["list", "array", "collection", "element", "index", "append", "insert", "remove"],
                "conditional|if|else|statement": ["condition", "if", "else", "true", "false", "compare", "logic", "execution"],
                "string|text|character": ["string", "text", "character", "concatenate", "format", "quote"],
                "number|integer|float": ["number", "integer", "float", "decimal", "arithmetic", "sum"],
                "dictionary|key|value": ["dictionary", "key", "value", "map", "lookup", "pair"],
            },
            "intermediate": {
                "inheritance|extend|class|parent": ["inherit", "extend", "parent", "child", "override", "base", "derived"],
                "polymorphism|override|method": ["polymorphism", "override", "method", "form", "behavior", "type"],
                "recursion|recursive": ["recursion", "recursive", "base case", "call", "factorial", "stack"],
                "exception|error|try|catch": ["exception", "error", "try", "except", "catch", "handle", "raise"],
                "file|input|output|read|write": ["file", "read", "write", "input", "output", "stream", "open"],
                "module|import|package": ["module", "import", "package", "namespace", "library"],
                "list comprehension|generator": ["comprehension", "generator", "list", "expression", "yield"],
            },
            "advanced": {
                "decorator|wrapper": ["decorator", "wrapper", "function", "syntax sugar", "modify", "behavior"],
                "async|await|concurrent": ["async", "await", "concurrent", "future", "non-blocking", "coroutine"],
                "metaclass|type|class": ["metaclass", "type", "instance", "create", "customize"],
                "context manager|with": ["context", "manager", "resource", "cleanup", "enter", "exit"],
                "design pattern|architecture": ["pattern", "design", "architecture", "optimization"],
            }
        },
        "javascript": {
            "beginner": {
                "variable|declare|let|const": ["var", "let", "const", "store", "value", "declare", "variable"],
                "function|define|return": ["function", "block", "code", "reusable", "return", "parameter"],
                "hoisting|declaration|undefined": ["hoisting", "move", "top", "undefined", "declaration"],
                "array|list": ["array", "list", "element", "index", "push", "pop"],
                "object|property|key": ["object", "property", "key", "value", "access"],
            },
            "intermediate": {
                "closure|scope": ["closure", "scope", "function", "inner", "outer", "access"],
                "async|promise|callback": ["promise", "callback", "await", "async", "non-blocking", "then"],
                "this|context|method": ["context", "object", "method", "reference", "bind"],
                "event|listener|handler": ["event", "listener", "handler", "trigger", "response"],
            }
        },
        "java": {
            "beginner": {
                "oop|class|object": ["object", "class", "encapsulation", "inheritance", "polymorphism", "oop"],
                "class|blueprint|template": ["blueprint", "object", "template", "attributes", "methods"],
                "inheritance|extend|parent": ["class", "extend", "parent", "inheritance", "reuse"],
            }
        }
    },
    "data_structures": {
        "general": {
            "beginner": {
                "array|collection": ["array", "collection", "element", "index", "contiguous", "size"],
                "stack|lifo|push": ["LIFO", "push", "pop", "top", "stack"],
                "queue|fifo|enqueue": ["FIFO", "enqueue", "dequeue", "queue", "fifo"],
            },
            "intermediate": {
                "linkedlist|node|pointer": ["node", "pointer", "reference", "dynamic", "next", "linkedlist"],
                "tree|hierarchy|node": ["hierarchy", "root", "leaf", "node", "parent", "child"],
                "hash|table|collision": ["key", "value", "hash", "collision", "bucket"],
            }
        }
    }
}


def extract_keywords_from_answer(answer: str) -> List[str]:
    """Extract important keywords from answer using NLP"""
    if not answer:
        return []
    
    keywords = []
    
    # Convert to lowercase and split
    words = answer.lower().split()
    
    # Remove common words
    stopwords = {
        'the', 'a', 'an', 'and', 'or', 'but', 'is', 'are', 'was', 'were',
        'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
        'it', 'its', 'i', 'you', 'he', 'she', 'they', 'in', 'on', 'at',
        'to', 'for', 'of', 'with', 'by', 'from', 'this', 'that', 'these',
        'if', 'then', 'can', 'could', 'would', 'should', 'may', 'might',
        'must', 'shall', 'will', 'just', 'also', 'as', 'more', 'most'
    }
    
    for word in words:
        # Remove punctuation
        clean_word = re.sub(r'[^a-z0-9]', '', word)
        if clean_word and clean_word not in stopwords and len(clean_word) > 2:
            keywords.append(clean_word)
    
    return keywords


def calculate_semantic_similarity(answer: str, expected_keywords: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Calculate semantic similarity between answer and expected keywords
    Returns: (similarity_score, found_keywords, missing_keywords)
    Enhanced to handle partial matches and synonyms
    """
    answer_lower = answer.lower()
    
    found = []
    missing = []
    
    for keyword in expected_keywords:
        keyword_lower = keyword.lower()
        # Check for keyword anywhere in answer (whole word)
        if keyword_lower in answer_lower:
            found.append(keyword_lower)
        # Check for partial match (suffix/prefix)
        elif any(word.startswith(keyword_lower[:3]) or word.endswith(keyword_lower[-3:] if len(keyword_lower) >= 3 else keyword_lower) 
                 for word in answer_lower.split()):
            found.append(keyword_lower)
        else:
            missing.append(keyword_lower)
    
    # Calculate similarity score with minimum boost for answering
    if not expected_keywords:
        similarity = 0.6  # Good faith for non-target questions
    else:
        base_similarity = len(found) / len(expected_keywords)
        # Add 0.15 bonus if answer is substantial and reasonable
        if len(answer_lower.split()) > 10:
            similarity = min(1.0, base_similarity + 0.15)
        else:
            similarity = base_similarity
    
    return similarity, found, missing


def evaluate_answer_quality(answer: str) -> Dict:
    """
    Evaluate overall quality of answer with improved metrics
    Returns metrics for length, clarity, structure, technical depth
    """
    if not answer:
        return {"length": 0, "clarity": 0, "depth": 0, "overall": 0}
    
    # Word count
    words = answer.split()
    word_count = len(words)
    
    # Length score (0-3): prefer 30-150 words for comprehensive but concise answers
    if word_count < 10:
        length_score = 0.5
    elif word_count < 25:
        length_score = 1.5
    elif word_count <= 150:
        length_score = 3
    elif word_count <= 300:
        length_score = 2.5
    else:
        length_score = 1.5  # Too verbose
    
    # Clarity and structure score (0-3): sentence quality
    sentences = re.split(r'[.!?]+', answer)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    clarity_score = 0
    if sentences:
        avg_sentence_length = word_count / len(sentences)
        num_sentences = len(sentences)
        
        # Good structure: 3-6 sentences with 8-20 words per sentence
        if 3 <= num_sentences <= 10 and 8 <= avg_sentence_length <= 20:
            clarity_score = 3
        elif 2 <= num_sentences and 6 <= avg_sentence_length <= 25:
            clarity_score = 2.5
        elif num_sentences > 0:
            clarity_score = 1.5
    
    # Technical depth (0-4): checks for examples, explanations, and technical terms
    answer_lower = answer.lower()
    technical_indicators = [
        'example', 'instances', 'code', 'function', 'method', 'class',
        'algorithm', 'specifically', 'implements', 'process', 'mechanism',
        'structure', 'pattern', 'concept', 'implementation', 'parameter',
        'return', 'initialize', 'syntax', 'logic', 'iteration', 'recursion'
    ]
    
    tech_count = sum(1 for indicator in technical_indicators if indicator in answer_lower)
    
    # Check for example words
    example_count = sum(1 for word in ['example', 'for instance', 'such as', 'like', 'e.g.', 'case'] if word in answer_lower)
    
    depth_score = min(tech_count * 0.15 + example_count * 0.3, 4.0)
    
    overall = length_score + clarity_score + depth_score
    
    return {
        "length": round(length_score, 1),
        "clarity": round(clarity_score, 1),
        "depth": round(depth_score, 1),
        "overall": round(overall, 1)
    }


def detect_copy_paste(answer: str, question: str) -> Dict:
    """Detect answers that reuse too much of the question text or are overly repetitive."""
    answer_tokens = [w for w in re.findall(r'\w+', answer.lower()) if len(w) > 2]
    question_tokens = [w for w in re.findall(r'\w+', question.lower()) if len(w) > 2]

    if not answer_tokens or not question_tokens:
        return {"overlap_ratio": 0.0, "unique_ratio": 0.0, "suspicious": False}

    overlap = sum(1 for token in answer_tokens if token in question_tokens)
    overlap_ratio = overlap / len(answer_tokens)
    unique_ratio = len(set(answer_tokens)) / len(answer_tokens)
    suspicious = overlap_ratio > 0.6 and unique_ratio < 0.55

    return {
        "overlap_ratio": round(overlap_ratio, 2),
        "unique_ratio": round(unique_ratio, 2),
        "suspicious": suspicious
    }


def get_expected_keywords(job_role: str, level: str, question: str, language: str = "python") -> List[str]:
    """
    Get expected keywords for a given question, role and level
    Smart keyword extraction with fallback
    """
    question_lower = question.lower()
    db = EXPECTED_ANSWERS_DB
    
    all_keywords = []
    
    # Get all available keywords for this language and level
    if "programming" in db and language in db["programming"]:
        if level in db["programming"][language]:
            for topic_keywords in db["programming"][language][level].values():
                all_keywords.extend(topic_keywords)
    
    # Try to find matching topic keywords
    if "programming" in db and language in db["programming"] and level in db["programming"][language]:
        for topic_key, keywords in db["programming"][language][level].items():
            # Split topic by | to get alternative topic names
            topic_variations = topic_key.split("|")
            for topic in topic_variations:
                if topic in question_lower:
                    return keywords
    
    # If still no match, look for any matching word in question
    if all_keywords:
        # Find keywords that match question content
        matched = [kw for kw in all_keywords if kw in question_lower or question_lower.find(kw[:3]) != -1]
        if matched:
            return matched
        # Return most common relevant keywords as fallback
        return all_keywords[:5]
    
    # Final fallback with comprehensive keywords
    return ["explain", "understand", "concept", "define", "example", "implementation", "code", "logic"]


def generate_feedback(score: float, rating: str) -> str:
    """Generate personalized feedback based on score (0-10 scale)"""
    if score >= 9:
        return "Excellent! Your answer demonstrates deep understanding with clear explanations and relevant examples. Outstanding technical knowledge."
    elif score >= 7.5:
        return "Very good! You covered the main concepts clearly. Consider adding more specific examples or edge cases for completeness."
    elif score >= 6:
        return "Good effort. You understand the topic but could provide more depth. Try including implementation details or real-world examples."
    elif score >= 4.5:
        return "Fair attempt. You have the basic concept but missing important details. Review this topic and practice with examples."
    elif score >= 3:
        return "Needs improvement. Your answer lacks key details or clarity. Study the fundamentals and explain step-by-step."
    else:
        return "Please review this topic thoroughly. Study the basics and practice explaining the concept clearly with examples."


def evaluate_answer(question: str, answer: str, job_role: str = "software", level: str = "beginner", language: str = "python") -> Dict:
    """
    Comprehensive NLP evaluation of interview answer with improved accuracy
    Scores on a 0-10 scale for clarity and simplicity
    
    Args:
        question: The interview question
        answer: User's answer
        job_role: Job role (software, data_scientist, etc.)
        level: Difficulty level
        language: Programming language (if applicable)
    
    Returns:
        Dict with evaluation results (score 0-10)
    """
    
    if not answer or len(answer.strip()) < 5:
        return {
            "score": 1.5,
            "confidence": 0.95,
            "feedback": "Your answer is too short. Please provide a more detailed response with examples.",
            "improvements": ["Expand your answer with more details", "Provide concrete examples", "Explain both the 'what' and the 'why'"],
            "keywords_found": [],
            "keywords_missing": get_expected_keywords(job_role, level, question, language),
            "rating": "poor"
        }
    
    # Get expected keywords for this question
    expected_keywords = get_expected_keywords(job_role, level, question, language)
    
    # Calculate semantic similarity
    semantic_sim, found_keywords, missing_keywords = calculate_semantic_similarity(answer, expected_keywords)
    
    # Evaluate answer quality with improved metrics
    quality_metrics = evaluate_answer_quality(answer)
    
    # Detect copy/paste or overly repetitive phrasing from the question
    copy_check = detect_copy_paste(answer, question)
    copy_penalty = 0
    copy_warning = None
    if copy_check["suspicious"]:
        copy_penalty = 1.5  # Reduce by 1.5 points for copy-paste
        copy_warning = (
            "Your answer appears too similar to the question wording. "
            "Explain the concept in your own words and avoid repeating the question text."
        )
    
    # IMPROVED 0-10 SCORING - FAIR BUT REWARDING
    # Semantic match (40% weight): 0-4 points - More weight for correct concepts
    semantic_score = semantic_sim * 4
    
    # Quality metrics (60% weight): 0-6 points 
    quality_overall = quality_metrics["overall"]
    quality_score = min((quality_overall / 10) * 6, 6.0)
    
    # BONUSES FOR GOOD FAITH ANSWERS
    answer_word_count = len(answer.split())
    bonus = 0
    
    # Bonus for substantive answer (20+ words)
    if answer_word_count >= 20:
        bonus += 1.0
    elif answer_word_count >= 15:
        bonus += 0.5
    
    # Bonus for having most keywords (80%+ match)
    if semantic_sim >= 0.8:
        bonus += 1.0
    elif semantic_sim >= 0.6:
        bonus += 0.5
    
    # Add bonuses to score
    quality_score = min(quality_score + bonus, 6.0)
    
    # Final score calculation - simpler and more fair
    final_score = semantic_score + quality_score - copy_penalty
    final_score = max(0, min(10, final_score))  # Ensure 0-10 range
    final_score = round(final_score, 1)
    
    # Calculate confidence based on semantic similarity
    confidence = round(min(semantic_sim + 0.2, 1.0), 2)  # Add base confidence
    
    # Rating thresholds for 0-10 scale
    if final_score >= 8.0:
        rating = "excellent"
    elif final_score >= 6.5:
        rating = "good"
    elif final_score >= 5.0:
        rating = "fair"
    else:
        rating = "poor"
    
    # Generate improvements
    improvements = []
    
    if semantic_sim < 0.5:
        improvements.append("Focus on addressing the core topic of the question")
    
    if missing_keywords and len(missing_keywords) > 0:
        improvements.append(f"Discuss: {', '.join(missing_keywords[:2])}")
    
    if quality_metrics["length"] < 1.5:
        improvements.append("Provide more details and expand your explanation")
    
    if quality_metrics["depth"] < 2.0:
        improvements.append("Add specific examples or technical details")
    
    if quality_metrics["clarity"] < 2.0:
        improvements.append("Use clearer structure with well-formed sentences")
    
    if not improvements:
        improvements.append("Excellent work! Keep practicing and refining your answers.")
    
    return {
        "score": final_score,
        "confidence": confidence,
        "feedback": generate_feedback(final_score, rating),
        "improvements": improvements[:3],  # Limit to top 3 improvements
        "keywords_found": found_keywords,
        "keywords_missing": missing_keywords[:3] if missing_keywords else [],  # Limit to top 3
        "rating": rating,
        "copy_warning": copy_warning,
        "copy_check": copy_check
    }
