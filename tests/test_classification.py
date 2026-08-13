from backend.pipeline.classify import classify_document
from backend.models.schemas import DocType


def test_classify_progress_claim(mock_provider):
    text = "PROGRESS CLAIM No. 5 - For work completed during May 2026"
    result = classify_document(text, mock_provider)
    assert result.doc_type == DocType.PROGRESS_CLAIM
    assert result.confidence > 0.5


def test_classify_tax_invoice(mock_provider):
    text = "TAX INVOICE for supply of structural steel"
    result = classify_document(text, mock_provider)
    assert result.doc_type == DocType.TAX_INVOICE


def test_classify_unknown_graceful(mock_provider):
    text = "Random text with no construction document indicators at all."
    result = classify_document(text, mock_provider)
    assert result.doc_type == DocType.UNKNOWN
    assert isinstance(result.confidence, float)


def test_classify_handles_provider_error(mock_provider, monkeypatch):
    def bad_classify(text):
        raise RuntimeError("provider down")

    monkeypatch.setattr(mock_provider, "classify", bad_classify)
    result = classify_document("some text", mock_provider)
    assert result.doc_type == DocType.UNKNOWN
    assert result.confidence == 0.0
