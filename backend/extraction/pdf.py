from pathlib import Path
import pymupdf


def extract_text(pdf_path: Path) -> str:
    doc = pymupdf.open(str(pdf_path))
    pages: list[str] = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()
    full_text = "\n\n".join(pages).strip()
    if len(full_text) < 50:
        return _pdfplumber_fallback(pdf_path)
    return full_text


def _pdfplumber_fallback(pdf_path: Path) -> str:
    import pdfplumber
    with pdfplumber.open(str(pdf_path)) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n\n".join(pages).strip()
