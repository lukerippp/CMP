from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)
SAMPLES = Path(__file__).parent.parent / "samples"


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_upload_rejects_non_pdf():
    resp = client.post(
        "/api/upload",
        files={"file": ("test.txt", b"not a pdf", "text/plain")},
    )
    assert resp.status_code == 400


def test_upload_progress_claim(mock_provider):
    pdf = SAMPLES / "synthetic_progress_claim.pdf"
    if not pdf.exists():
        pytest.skip("Synthetic samples not generated; run samples/gen_samples.py")
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf, "rb") as f:
            resp = client.post(
                "/api/upload",
                files={"file": ("synthetic_progress_claim.pdf", f, "application/pdf")},
            )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"]
    assert data["filename"] == "synthetic_progress_claim.pdf"
    assert data["card"]["doc_type"] == "progress_claim"
    assert data["card"]["disclaimer"] == (
        "This is a summary tool, not advice. "
        "Verify all figures and details against the original document."
    )
    assert "plain_summary" in data["card"]
    assert "claim_period" in data["card"]


def test_upload_tax_invoice(mock_provider):
    pdf = SAMPLES / "synthetic_tax_invoice.pdf"
    if not pdf.exists():
        pytest.skip("Synthetic samples not generated")
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf, "rb") as f:
            resp = client.post(
                "/api/upload",
                files={"file": ("synthetic_tax_invoice.pdf", f, "application/pdf")},
            )
    assert resp.status_code == 200
    data = resp.json()
    assert data["card"]["doc_type"] == "tax_invoice"
    assert data["card"]["disclaimer"]


def test_upload_subcontract(mock_provider):
    pdf = SAMPLES / "synthetic_subcontract.pdf"
    if not pdf.exists():
        pytest.skip("Synthetic samples not generated")
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf, "rb") as f:
            resp = client.post(
                "/api/upload",
                files={"file": ("synthetic_subcontract.pdf", f, "application/pdf")},
            )
    assert resp.status_code == 200
    data = resp.json()
    assert data["card"]["doc_type"] == "subcontract"
    assert data["card"]["disclaimer"]


def test_get_document_after_upload(mock_provider):
    pdf = SAMPLES / "synthetic_progress_claim.pdf"
    if not pdf.exists():
        pytest.skip("Synthetic samples not generated")
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf, "rb") as f:
            upload = client.post(
                "/api/upload",
                files={"file": ("synthetic_progress_claim.pdf", f, "application/pdf")},
            )
    doc_id = upload.json()["id"]
    get = client.get(f"/api/documents/{doc_id}")
    assert get.status_code == 200
    assert get.json()["id"] == doc_id
    assert get.json()["card"]["disclaimer"]


def test_get_nonexistent_document():
    resp = client.get("/api/documents/does-not-exist-ever")
    assert resp.status_code == 404


def test_disclaimer_on_every_upload(mock_provider):
    expected = (
        "This is a summary tool, not advice. "
        "Verify all figures and details against the original document."
    )
    for pdf_name in [
        "synthetic_progress_claim.pdf",
        "synthetic_tax_invoice.pdf",
        "synthetic_subcontract.pdf",
    ]:
        pdf = SAMPLES / pdf_name
        if not pdf.exists():
            pytest.skip(f"{pdf_name} not generated")
        with patch("backend.api.routes.get_provider", return_value=mock_provider):
            with open(pdf, "rb") as f:
                resp = client.post(
                    "/api/upload",
                    files={"file": (pdf_name, f, "application/pdf")},
                )
        assert resp.json()["card"]["disclaimer"] == expected, f"Missing disclaimer for {pdf_name}"
