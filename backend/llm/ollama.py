import json
import requests
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard,
    GeotechnicalReportCard, DISCLAIMER
)

CLASSIFY_SYSTEM = (
    "You are a document classifier for Queensland construction documents. "
    "Return JSON with fields: doc_type (one of: progress_claim, payment_schedule, "
    "tax_invoice, rcti, subcontract, variation, eot, statutory_declaration, "
    "compliance_certificate, geotechnical_report, engineering_report, "
    "inspection_report, unknown), confidence (0.0 to 1.0), reasoning (string). "
    "Return only valid JSON, no prose."
)

TIER1_SYSTEM = (
    "Extract a structured summary from this Queensland construction document. "
    "Return JSON with: "
    "parties (list of {role, name, abn}), "
    "dates (list of {label, value, source_text}), "
    "monetary_amounts (list of {label, amount, currency, source_text}), "
    "reference_numbers (list of {label, value}), "
    "plain_summary (string beginning with 'The document states' or 'The document is'), "
    "notable_observations (list of {observation, source_text, severity: 'info'|'review'}). "
    "NEVER assert validity, compliance, or legal consequence. "
    "Surface only what the document explicitly states. Return only valid JSON."
)

PROGRESS_CLAIM_SYSTEM = (
    TIER1_SYSTEM
    + " Additionally extract: "
    "claim_period (string), "
    "work_completed_to_date ({label, amount, currency, source_text}), "
    "previously_claimed, this_claim, retention_amount, "
    "retention_percent (string), gst_amount, total_with_gst, "
    "contract_reference (string), qbcc_form_number (string). "
    "Use null for any field not present in the document."
)

GEOTECHNICAL_SYSTEM = (
    "Extract a comprehensive structured summary from this geotechnical investigation report. "
    "Return JSON with ALL of these fields: "
    "parties (list of {role, name, abn}), "
    "dates (list of {label, value, source_text}), "
    "monetary_amounts (list of {label, amount, currency, source_text}), "
    "reference_numbers (list of {label, value}), "
    "plain_summary (string beginning 'The document is' or 'The document states'), "
    "notable_observations (list of {observation, source_text, severity: 'info'|'review'}), "
    "site_address (string), project_description (string), "
    "report_number (string), issue_status (string), "
    "fieldwork_dates (string), boreholes_count (integer), max_depth_m (float), "
    "investigation_methods (list of strings), "
    "soil_profile_summary (string), groundwater_depth_range (string), "
    "design_groundwater_level (string), "
    "site_classification_as2870 (string), design_soil_movement_mm (string), "
    "rock_type (string), rqd_range (string), ucs_range_mpa (string), "
    "rock_mass_rating (string), "
    "recommended_foundation_type (string), founding_level (string), "
    "indicative_capacity (string), "
    "seismic_hazard_factor (string), liquefaction_assessment (string), "
    "key_findings (list of strings — 5-10 items), "
    "construction_considerations (list of strings — 3-8 items). "
    "Use null for absent fields. Return only valid JSON, no prose. "
    "NEVER assert compliance, validity, or legal consequence."
)


class OllamaProvider(LLMProvider):
    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str = "http://localhost:11434",
    ):
        self.model = model
        self.api_url = f"{base_url}/api/generate"

    def _call(self, prompt: str, system: str) -> dict:
        resp = requests.post(
            self.api_url,
            json={
                "model": self.model,
                "prompt": prompt,
                "system": system,
                "stream": False,
                "format": "json",
            },
            timeout=120,
        )
        resp.raise_for_status()
        return json.loads(resp.json()["response"])

    def classify(self, text: str) -> DocClassification:
        try:
            data = self._call(text[:4000], CLASSIFY_SYSTEM)
            return DocClassification(**data)
        except Exception:
            return DocClassification(
                doc_type=DocType.UNKNOWN, confidence=0.0, reasoning="Parse error"
            )

    def summarise_tier1(self, text: str) -> Tier1Card:
        data = self._call(text[:6000], TIER1_SYSTEM)
        data.setdefault("plain_summary", "The document contains construction information.")
        data.setdefault("disclaimer", DISCLAIMER)
        return Tier1Card(**{k: v for k, v in data.items() if k in Tier1Card.model_fields})

    def summarise_progress_claim(self, text: str) -> ProgressClaimCard:
        data = self._call(text[:6000], PROGRESS_CLAIM_SYSTEM)
        data.setdefault("plain_summary", "The document states a progress claim.")
        data.setdefault("disclaimer", DISCLAIMER)
        return ProgressClaimCard(
            **{k: v for k, v in data.items() if k in ProgressClaimCard.model_fields}
        )

    def summarise_geotechnical(self, text: str) -> GeotechnicalReportCard:
        data = self._call(text[:12000], GEOTECHNICAL_SYSTEM)
        data.setdefault(
            "plain_summary", "The document is a geotechnical investigation report."
        )
        data.setdefault("disclaimer", DISCLAIMER)
        return GeotechnicalReportCard(
            **{k: v for k, v in data.items() if k in GeotechnicalReportCard.model_fields}
        )

    def summarise_structured(
        self, text: str, schema_class: type, instruction: str, max_chars: int = 10000
    ) -> Tier1Card:
        data = self._call(text[:max_chars], instruction)
        data.setdefault("plain_summary", "The document is a construction document.")
        data.setdefault("disclaimer", DISCLAIMER)
        return schema_class(
            **{k: v for k, v in data.items() if k in schema_class.model_fields}
        )
