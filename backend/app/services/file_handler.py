# app/services/file_handler.py

import fitz  # PyMuPDF for PDF
import docx
import os

def extract_text_from_pdf(file_path: str) -> str:
    """Extracts text content from a PDF file."""
    text = ""
    try:
        pdf_document = fitz.open(file_path)
        for page in pdf_document:
            text += page.get_text("text")
        pdf_document.close()
        print(f"[INFO] Extracted text from PDF: {os.path.basename(file_path)}")
    except Exception as e:
        print(f"[ERROR] Failed to extract text from PDF: {e}")
    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    """Extracts text content from a DOCX file."""
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
        print(f"[INFO] Extracted text from DOCX: {os.path.basename(file_path)}")
    except Exception as e:
        print(f"[ERROR] Failed to extract text from DOCX: {e}")
    return text.strip()


def extract_text_from_txt(file_path: str) -> str:
    """Extracts text content from a TXT file."""
    text = ""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        print(f"[INFO] Extracted text from TXT: {os.path.basename(file_path)}")
    except Exception as e:
        print(f"[ERROR] Failed to extract text from TXT: {e}")
    return text.strip()


def extract_text_from_file(file_path: str) -> str:
    """Auto-detects file type and extracts text accordingly."""
    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    elif file_path.endswith(".txt"):
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_path}")
