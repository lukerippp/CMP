from pathlib import Path
import pytest
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard,
    MonetaryAmount, Party, DISCLAIMER,
)

SAMPLES = Path(__file__).parent.parent / "samples"


class MockProvider(LLMProvider):
    def classify(self, text: str) -> DocClassification:
        t = text.lower()
        # Check more specific phrases first to avoid false positives
        # (a subcontract can mention "progress claims" in passing)
        if "subcontract agreement" in t:
            return DocClassification(
                doc_type=DocType.SUBCONTRACT,
                confidence=0.92,
                reasoning="Found 'subcontract agreement' heading.",
            )
        if "tax invoice" in t:
            return DocClassification(
                doc_type=DocType.TAX_INVOICE,
                confidence=0.90,
                reasoning="Found 'tax invoice'.",
            )
        if "progress claim" in t:
            return DocClassification(
                doc_type=DocType.PROGRESS_CLAIM,
                confidence=0.95,
                reasoning="Found 'progress claim' in text.",
            )
        return DocClassification(
            doc_type=DocType.UNKNOWN,
            confidence=0.3,
            reasoning="No clear indicators.",
        )

    def summarise_tier1(self, text: str) -> Tier1Card:
        return Tier1Card(
            doc_type=DocType.UNKNOWN,
            confidence=0.5,
            plain_summary="The document states general construction information.",
            disclaimer=DISCLAIMER,
        )

    def summarise_progress_claim(self, text: str) -> ProgressClaimCard:
        return ProgressClaimCard(
            plain_summary="The document states a progress claim.",
            parties=[Party(role="subcontractor", name="Test Pty Ltd", abn="12 345 678 901")],
            monetary_amounts=[
                MonetaryAmount(
                    label="This Claim",
                    amount=50000.0,
                    currency="AUD",
                    source_text="$50,000.00",
                )
            ],
            this_claim=MonetaryAmount(
                label="This Claim",
                amount=50000.0,
                currency="AUD",
                source_text="$50,000.00",
            ),
            claim_period="May 2026",
            disclaimer=DISCLAIMER,
        )


@pytest.fixture
def mock_provider():
    return MockProvider()


@pytest.fixture
def sample_progress_claim_pdf():
    return SAMPLES / "synthetic_progress_claim.pdf"


@pytest.fixture
def sample_tax_invoice_pdf():
    return SAMPLES / "synthetic_tax_invoice.pdf"


@pytest.fixture
def sample_subcontract_pdf():
    return SAMPLES / "synthetic_subcontract.pdf"
