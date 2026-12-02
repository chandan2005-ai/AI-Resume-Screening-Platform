import os

from werkzeug.utils import secure_filename

from .nlp import estimate_experience, extract_skills, summarize

ALLOWED = {".pdf", ".docx"}


def extract_document_text(path, extension):
    if extension == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(path)
            if reader.is_encrypted:
                try:
                    reader.decrypt("")
                except Exception as exc:
                    raise ValueError("This PDF is password-protected. Please upload an unlocked copy.") from exc
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("Could not read this PDF. Please upload a valid, text-based PDF.") from exc
    if extension == ".docx":
        try:
            from docx import Document
            document = Document(path)
            paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
            table_text = [cell.text for table in document.tables for row in table.rows for cell in row.cells if cell.text.strip()]
            return "\n".join(paragraphs + table_text)
        except Exception as exc:
            raise ValueError("Could not read this DOCX document. Please upload a valid Word document.") from exc
    raise ValueError("Unsupported file type. Upload a PDF or DOCX resume.")


def analyse_resume(path, filename):
    extension = os.path.splitext(filename.lower())[1]
    if extension not in ALLOWED:
        raise ValueError("Unsupported file type. Upload a PDF or DOCX resume.")
    text = extract_document_text(path, extension)
    skills = extract_skills(text)
    return {
        "skills": skills,
        "experience": estimate_experience(text),
        "summary": summarize(text, skills),
        "extracted_text": text,
        "file_name": secure_filename(filename) or "resume",
    }
