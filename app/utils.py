# app/utils.py

import os
import fitz  # PyMuPDF
import docx  # python-docx
import logging

logger = logging.getLogger(__name__)

def load_documents_from_folder(folder_path: str) -> list[dict]:
    """
    Load and extract text from all PDF and DOCX files in a folder.
    Returns list of dicts with filename and extracted text.
    """
    documents = []

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        if filename.lower().endswith(".pdf"):
            text = extract_text_from_pdf(file_path)
        elif filename.lower().endswith(".docx"):
            text = extract_text_from_docx(file_path)
        else:
            continue  # skip unsupported formats

        if text:
            documents.append({
                "filename": filename,
                "text": text
            })

    return documents


def extract_text_from_pdf(file_path: str) -> str | None:
    """
    Extract full text from a PDF using PyMuPDF.
    """
    try:
        doc = fitz.open(file_path)
        text = "".join(page.get_text() for page in doc)
        doc.close()
        return text.strip()
    except Exception as e:
        logger.error(f"Failed to read PDF {file_path}: {e}")
        return None


def extract_text_from_docx(file_path: str) -> str | None:
    """
    Extract full text from a DOCX file using python-docx.
    """
    try:
        doc = docx.Document(file_path)
        text = "\n".join(para.text for para in doc.paragraphs)
        return text.strip()
    except Exception as e:
        logger.error(f"Failed to read DOCX {file_path}: {e}")
        return None


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    """
    Split text into overlapping chunks of fixed size.
    """
    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start += chunk_size - overlap

    return chunks
