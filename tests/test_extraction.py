from pathlib import Path
import pytest
from backend.extraction.pdf import extract_text

SAMPLES = Path(__file__).parent.parent / "samples"


def _make_pdf(path: Path, lines: list[str]) -> None:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    c = canvas.Canvas(str(path), pagesize=A4)
    y = 780
    for line in lines:
        c.drawString(50, y, line)
        y -= 15
    c.save()


def test_extract_text_returns_string(tmp_path):
    pdf_path = tmp_path / "test.pdf"
    _make_pdf(pdf_path, ["PROGRESS CLAIM No. 5", "Claimed Amount: $50,000.00"])
    text = extract_text(pdf_path)
    assert isinstance(text, str)
    assert len(text) > 10


def test_extract_text_finds_keywords(tmp_path):
    pdf_path = tmp_path / "claim.pdf"
    _make_pdf(pdf_path, ["PROGRESS CLAIM", "Contract No: ABC-2024-001"])
    text = extract_text(pdf_path)
    assert "PROGRESS CLAIM" in text


def test_extract_progress_claim_sample():
    pdf = SAMPLES / "synthetic_progress_claim.pdf"
    if not pdf.exists():
        pytest.skip(
            "Synthetic samples not yet generated; run samples/gen_samples.py")
    text = extract_text(pdf)
    assert "PROGRESS CLAIM" in text
    assert "50,000" in text


def test_extract_tax_invoice_sample():
    pdf = SAMPLES / "synthetic_tax_invoice.pdf"
    if not pdf.exists():
        pytest.skip("Synthetic samples not yet generated")
    text = extract_text(pdf)
    assert "TAX INVOICE" in text
    assert "44,000" in text
