import os
from google import genai
from google.genai import types as gtypes
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, Tier1Card, ProgressClaimCard, GeotechnicalReportCard, DISCLAIMER
)

CLASSIFY_INSTRUCTION = (
    "Classify this Queensland construction document. "
    "Return doc_type (one of: progress_claim, payment_schedule, tax_invoice, rcti, "
    "subcontract, variation, eot, statutory_declaration, compliance_certificate, "
    "geotechnical_report, engineering_report, inspection_report, unknown), "
    "confidence (0.0-1.0), and reasoning. "
    "Never assert legal validity or consequences."
)

GEOTECHNICAL_INSTRUCTION = (
    "Extract a comprehensive structured summary from this geotechnical investigation report. "
    "Begin plain_summary with 'The document is' or 'The document states'. "
    "Surface every detail explicitly stated in the document — do not invent or infer. "
    "Fill all fields where the document provides supporting text; use null only when "
    "a field is genuinely absent. "
    "For key_findings and construction_considerations, extract full descriptive sentences "
    "from the report's own language — aim for 5–10 items each where the text supports it. "
    "investigation_methods should list every method named (e.g. rotary borehole, SPT, DCP, "
    "permeability test, Shelby tube, point load, UCS, consolidation). "
    "notable_observations should capture any flagged risks, limitations, or items requiring "
    "engineer verification — severity 'review' for anything requiring action, 'info' otherwise. "
    "Never assert compliance, validity, contractual obligation, or legal consequence. "
    "Surface only what the document explicitly states."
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

    def summarise_geotechnical(self, text: str) -> GeotechnicalReportCard:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:12000],
            config=self._config(
                GeotechnicalReportCard.model_json_schema(), GEOTECHNICAL_INSTRUCTION
            ),
        )
        card = GeotechnicalReportCard.model_validate_json(resp.text)
        card.disclaimer = DISCLAIMER
        return card

    def summarise_structured(
        self, text: str, schema_class: type, instruction: str, max_chars: int = 10000
    ) -> Tier1Card:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:max_chars],
            config=self._config(schema_class.model_json_schema(), instruction),
        )
        card = schema_class.model_validate_json(resp.text)
        card.disclaimer = DISCLAIMER
        return card
