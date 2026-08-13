import os
from google import genai
from google.genai import types as gtypes
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, Tier1Card, ProgressClaimCard, DISCLAIMER
)

CLASSIFY_INSTRUCTION = (
    "Classify this Queensland construction document. "
    "Return doc_type (from the enum), confidence (0.0-1.0), and reasoning. "
    "Never assert legal validity or consequences."
)

TIER1_INSTRUCTION = (
    "Extract a structured Tier-1 summary. "
    "Begin plain_summary with 'The document states' or 'The document is'. "
    "notable_observations must be phrased as document observations, never as instructions. "
    "Never assert validity, compliance, or legal consequence. "
    "Surface only what the document states."
)

PROGRESS_CLAIM_INSTRUCTION = (
    TIER1_INSTRUCTION
    + " Also fill all progress-claim-specific fields. Use null for absent fields."
)


class GeminiProvider(LLMProvider):
    def __init__(self) -> None:
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        self.model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-lite")

    def _config(
        self, schema: dict, instruction: str
    ) -> gtypes.GenerateContentConfig:
        return gtypes.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            system_instruction=instruction,
        )

    def classify(self, text: str) -> DocClassification:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:4000],
            config=self._config(
                DocClassification.model_json_schema(), CLASSIFY_INSTRUCTION
            ),
        )
        card = DocClassification.model_validate_json(resp.text)
        return card

    def summarise_tier1(self, text: str) -> Tier1Card:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:8000],
            config=self._config(
                Tier1Card.model_json_schema(), TIER1_INSTRUCTION),
        )
        card = Tier1Card.model_validate_json(resp.text)
        card.disclaimer = DISCLAIMER
        return card

    def summarise_progress_claim(self, text: str) -> ProgressClaimCard:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:8000],
            config=self._config(
                ProgressClaimCard.model_json_schema(), PROGRESS_CLAIM_INSTRUCTION
            ),
        )
        card = ProgressClaimCard.model_validate_json(resp.text)
        card.disclaimer = DISCLAIMER
        return card
