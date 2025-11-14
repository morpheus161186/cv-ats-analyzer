"""
Text Extraction Utilities
Functions to extract text from various document formats (PDF, Word, etc.)
"""

import PyPDF2
import pdfplumber
from docx import Document


def extract_text_from_pdf(file_path):
    """
    Extract text from a PDF file using pdfplumber (primary) with PyPDF2 fallback.

    Args:
        file_path (str): Path to the PDF file

    Returns:
        str: Extracted text from all pages, or empty string if extraction fails
    """
    # Try pdfplumber first (better extraction quality)
    try:
        with pdfplumber.open(file_path) as pdf:
            text_parts = []
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

            if text_parts:
                return '\n'.join(text_parts)
    except Exception as e:
        print(f"pdfplumber extraction failed: {e}")

    # Fallback to PyPDF2 if pdfplumber fails
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text_parts = []

            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

            if text_parts:
                return '\n'.join(text_parts)
    except Exception as e:
        print(f"PyPDF2 extraction failed: {e}")

    # Both methods failed, return empty string
    return ''


def extract_text_from_docx(file_path):
    """
    Extract text from a Microsoft Word document (.docx or .doc).

    Args:
        file_path (str): Path to the Word document

    Returns:
        str: Extracted text from paragraphs and tables, or empty string if extraction fails
    """
    try:
        doc = Document(file_path)
        text_parts = []

        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text_parts.append(' | '.join(row_text))

        # Combine all text
        if text_parts:
            return '\n'.join(text_parts)

    except Exception as e:
        print(f"Word document extraction failed: {e}")

    # Extraction failed, return empty string
    return ''


def extract_text_from_file(file_path):
    """
    Extract text from a file based on its extension.
    Main public function to use for text extraction.

    Supports:
    - PDF files (.pdf)
    - Word documents (.docx, .doc)

    Args:
        file_path (str): Path to the file

    Returns:
        str: Extracted text, or empty string if extraction fails or file type is unsupported
    """
    # Get file extension
    if '.' not in file_path:
        return ''

    extension = file_path.rsplit('.', 1)[1].lower()

    # Route to appropriate extraction function
    if extension == 'pdf':
        return extract_text_from_pdf(file_path)
    elif extension in ['doc', 'docx']:
        return extract_text_from_docx(file_path)
    else:
        print(f"Unsupported file type: .{extension}")
        return ''
