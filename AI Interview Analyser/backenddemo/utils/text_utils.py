# utils/text_utils.py

import re
from typing import List

def clean_text(text: str) -> str:
    """
    Clean text by removing extra spaces, newlines, and common noise.
    
    Args:
        text (str): Raw text.
    
    Returns:
        str: Cleaned text.
    """
    # Remove multiple spaces and newlines
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing spaces
    text = text.strip()
    return text

def remove_emails(text: str) -> str:
    """
    Remove email addresses from text.
    
    Args:
        text (str): Input text.
    
    Returns:
        str: Text without emails.
    """
    return re.sub(r'\S+@\S+', '', text)

def remove_phone_numbers(text: str) -> str:
    """
    Remove phone numbers from text.
    
    Args:
        text (str): Input text.
    
    Returns:
        str: Text without phone numbers.
    """
    # Matches common phone formats
    return re.sub(r'\+?\d[\d -]{8,}\d', '', text)

def extract_keywords(text: str, keywords: List[str]) -> List[str]:
    """
    Extract keywords from text.
    
    Args:
        text (str): Input text.
        keywords (List[str]): List of keywords to search for.
    
    Returns:
        List[str]: Keywords found in text.
    """
    text_lower = text.lower()
    found = [kw for kw in keywords if kw.lower() in text_lower]
    return found

def preprocess_resume(text: str) -> str:
    """
    Full preprocessing pipeline for resumes.
    
    Args:
        text (str): Raw resume text.
    
    Returns:
        str: Preprocessed and cleaned text.
    """
    text = remove_emails(text)
    text = remove_phone_numbers(text)
    text = clean_text(text)
    return text