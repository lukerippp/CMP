from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard, DISCLAIMER
)


def summarise_document(
    text: str,
    classification: DocClassification,
    provider: LLMProvider,
) -> Tier1Card | ProgressClaimCard:
    doc_type = classification.doc_type
    try:
        if doc_type == DocType.PROGRESS_CLAIM:
            card = provider.summarise_progress_claim(text)
        else:
            card = provider.summarise_tier1(text)
    except Exception as exc:
        return Tier1Card(
            doc_type=DocType.UNKNOWN,
            confidence=0.0,
            plain_summary="The document could not be summarised. A processing error occurred.",
            notable_observations=[],
            disclaimer=DISCLAIMER,
        )
    card.doc_type = doc_type
    card.confidence = classification.confidence
    card.disclaimer = DISCLAIMER
    return card
