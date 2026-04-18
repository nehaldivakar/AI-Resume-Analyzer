# utils/pdf_utils.py

import os
from typing import List
from PyPDF2 import PdfReader

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from a PDF file.
    
    Args:
        file_path (str): Path to the PDF file.
    
    Returns:
        str: The extracted text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found: {file_path}")
    
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF {file_path}: {e}")
    
    return text

def extract_texts_from_pdfs(folder_path: str) -> List[str]:
    """
    Extract text from all PDF files in a folder.
    
    Args:
        folder_path (str): Path to the folder containing PDFs.
    
    Returns:
        List[str]: List of extracted texts, one per PDF file.
    """
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"Folder not found: {folder_path}")
    
    pdf_texts = []
    for file_name in os.listdir(folder_path):
        if file_name.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, file_name)
            text = extract_text_from_pdf(file_path)
            pdf_texts.append(text)
    
    return pdf_texts

def save_text_to_file(text: str, output_path: str) -> None:
    """
    Save extracted text to a .txt file.
    
    Args:
        text (str): Text to save.
        output_path (str): Path for the output text file.
    """
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception as e:
        raise RuntimeError(f"Failed to save text to {output_path}: {e}")