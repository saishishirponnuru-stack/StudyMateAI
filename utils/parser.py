import os
import fitz  # PyMuPDF
import docx
from pptx import Presentation

def estimate_page_count(text):
    """Estimate page count based on word count (approx 300 words per page)."""
    words = text.split()
    return max(1, len(words) // 300)

def parse_pdf(file_path):
    """Extract text and page count from a PDF file."""
    text_content = []
    try:
        doc = fitz.open(file_path)
        page_count = len(doc)
        for page in doc:
            text_content.append(page.get_text())
        doc.close()
        return "\n".join(text_content), page_count
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return "", 0

def parse_docx(file_path):
    """Extract text and estimate pages from a Word document."""
    try:
        doc = docx.Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    full_text.append(cell.text)
        text = "\n".join(full_text)
        page_count = estimate_page_count(text)
        return text, page_count
    except Exception as e:
        print(f"Error parsing DOCX: {e}")
        return "", 0

def parse_pptx(file_path):
    """Extract text and slide count from a PowerPoint presentation."""
    try:
        prs = Presentation(file_path)
        slide_count = len(prs.slides)
        full_text = []
        for i, slide in enumerate(prs.slides):
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    slide_text.append(shape.text)
            full_text.append(f"--- Slide {i+1} ---\n" + "\n".join(slide_text))
        return "\n\n".join(full_text), slide_count
    except Exception as e:
        print(f"Error parsing PPTX: {e}")
        return "", 0

def parse_txt(file_path):
    """Extract text and estimate page count from a plain text file."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        page_count = estimate_page_count(text)
        return text, page_count
    except Exception as e:
        print(f"Error parsing TXT: {e}")
        return "", 0

def parse_file(file_path, file_extension):
    """Router function to extract text based on file extension."""
    ext = file_extension.lower().strip(".")
    if ext == "pdf":
        return parse_pdf(file_path)
    elif ext in ["docx", "doc"]:
        return parse_docx(file_path)
    elif ext in ["pptx", "ppt"]:
        return parse_pptx(file_path)
    elif ext == "txt":
        return parse_txt(file_path)
    else:
        # Fallback raw reading
        return parse_txt(file_path)
