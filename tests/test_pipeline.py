from backend.pipeline.classify import classify_document
from backend.pipeline.summarise import summarise_document
from backend.models.schemas import DocType, DocClassification, ProgressClaimCard, Tier1Card, DISCLAIMER


def test_summarise_progress_claim_returns_enriched_card(mock_provider):
    text = "PROGRESS CLAIM No. 5 - Claimed Amount: $50,000.00"
    classification = classify_document(text, mock_provider)
    card = summarise_document(text, classification, mock_provider)
    assert isinstance(card, ProgressClaimCard)
    assert card.doc_type == DocType.PROGRESS_CLAIM
    assert card.disclaimer == DISCLAIMER
    assert "The document states" in card.plain_summary


def test_summarise_tax_invoice_returns_tier1_card(mock_provider):
    text = "TAX INVOICE for supply of steel"
    classification = classify_document(text, mock_provider)
    card = summarise_document(text, classification, mock_provider)
    assert card.doc_type == DocType.TAX_INVOICE
    assert card.disclaimer == DISCLAIMER


def test_summarise_unknown_returns_tier1_card(mock_provider):
    classification = DocClassification(
        doc_type=DocType.UNKNOWN, confidence=0.3, reasoning="unclear"
    )
    card = summarise_document("Random text.", classification, mock_provider)
    assert isinstance(card, Tier1Card)
    assert card.disclaimer == DISCLAIMER


def test_summarise_handles_provider_error(mock_provider, monkeypatch):
    def bad_summarise(text):
        raise RuntimeError("provider down")

    monkeypatch.setattr(
        mock_provider, "summarise_progress_claim", bad_summarise)
    classification = DocClassification(
        doc_type=DocType.PROGRESS_CLAIM, confidence=0.9, reasoning="ok"
    )
    card = summarise_document("PROGRESS CLAIM", classification, mock_provider)
    assert card.doc_type == DocType.UNKNOWN
    assert card.disclaimer == DISCLAIMER


def test_disclaimer_always_present(mock_provider):
    for text in [
        "PROGRESS CLAIM",
        "TAX INVOICE",
        "SUBCONTRACT AGREEMENT",
        "random text",
    ]:
        classification = classify_document(text, mock_provider)
        card = summarise_document(text, classification, mock_provider)
        assert card.disclaimer == DISCLAIMER, f"Missing disclaimer for: {text}"
