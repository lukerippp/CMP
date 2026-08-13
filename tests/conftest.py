from pathlib import Path
import pytest
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard,
    GeotechnicalReportCard, MonetaryAmount, Party, DISCLAIMER,
    CARD_CLASS_REGISTRY,
)

SAMPLES = Path(__file__).parent.parent / "samples"


class MockProvider(LLMProvider):
    def summarise_structured(
        self, text: str, schema_class: type, instruction: str, max_chars: int = 10000
    ) -> Tier1Card:
        return schema_class(
            plain_summary=f"The document is a {schema_class.__name__} (mock summary).",
            disclaimer=DISCLAIMER,
        )

    def classify(self, text: str) -> DocClassification:
        t = text.lower()
        # More specific phrases checked first to avoid false positives
        if "subcontract agreement" in t:
            return DocClassification(
                doc_type=DocType.SUBCONTRACT,
                confidence=0.92,
                reasoning="Found 'subcontract agreement' heading.",
            )
        if "head contract" in t or "principal's contract" in t:
            return DocClassification(doc_type=DocType.HEAD_CONTRACT, confidence=0.93,
                                     reasoning="Found head contract indicators.")
        if "scope of works" in t or "specification" in t:
            return DocClassification(doc_type=DocType.SCOPE_OF_WORKS, confidence=0.88,
                                     reasoning="Found scope of works indicators.")
        if "bill of quantities" in t or "boq" in t:
            return DocClassification(doc_type=DocType.BILL_OF_QUANTITIES, confidence=0.94,
                                     reasoning="Found BOQ indicators.")
        if "tender" in t or "request for tender" in t or "rfq" in t:
            return DocClassification(doc_type=DocType.TENDER_SUBMISSION, confidence=0.90,
                                     reasoning="Found tender indicators.")
        if "cost report" in t or "cost-to-complete" in t or "cost to complete" in t:
            return DocClassification(doc_type=DocType.COST_REPORT, confidence=0.91,
                                     reasoning="Found cost report indicators.")
        if "delay claim" in t or "disruption claim" in t or "latent condition" in t:
            return DocClassification(doc_type=DocType.DELAY_CLAIM, confidence=0.90,
                                     reasoning="Found delay claim indicators.")
        if "progress report" in t or "monthly report" in t:
            return DocClassification(doc_type=DocType.PROGRESS_REPORT, confidence=0.88,
                                     reasoning="Found progress report indicators.")
        if "site diary" in t or "daily report" in t:
            return DocClassification(doc_type=DocType.SITE_DIARY, confidence=0.90,
                                     reasoning="Found site diary indicators.")
        if "meeting minutes" in t or "minutes of meeting" in t:
            return DocClassification(doc_type=DocType.MEETING_MINUTES, confidence=0.92,
                                     reasoning="Found meeting minutes indicators.")
        if "request for information" in t or "rfi" in t:
            return DocClassification(doc_type=DocType.RFI, confidence=0.91,
                                     reasoning="Found RFI indicators.")
        if "submittal" in t or "shop drawing" in t or "transmittal" in t:
            return DocClassification(doc_type=DocType.SUBMITTAL, confidence=0.89,
                                     reasoning="Found submittal indicators.")
        if "safe work method statement" in t or "swms" in t:
            return DocClassification(doc_type=DocType.SWMS, confidence=0.95,
                                     reasoning="Found SWMS indicators.")
        if "incident report" in t or "safety report" in t:
            return DocClassification(doc_type=DocType.INCIDENT_REPORT, confidence=0.91,
                                     reasoning="Found incident report indicators.")
        if "inspection and test plan" in t or "itp" in t:
            return DocClassification(doc_type=DocType.ITP, confidence=0.90,
                                     reasoning="Found ITP indicators.")
        if "geotechnical investigation" in t or "geotechnical report" in t:
            return DocClassification(
                doc_type=DocType.GEOTECHNICAL_REPORT,
                confidence=0.96,
                reasoning="Found 'geotechnical investigation' in text.",
            )
        if "engineering report" in t or "structural report" in t:
            return DocClassification(
                doc_type=DocType.ENGINEERING_REPORT,
                confidence=0.90,
                reasoning="Found engineering report indicators.",
            )
        if "inspection" in t and ("certificate" in t or "report" in t):
            return DocClassification(
                doc_type=DocType.INSPECTION_REPORT,
                confidence=0.88,
                reasoning="Found inspection report indicators.",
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

    def summarise_geotechnical(self, text: str) -> GeotechnicalReportCard:
        return GeotechnicalReportCard(
            plain_summary=(
                "The document is a geotechnical investigation report for a proposed "
                "mixed-use development, detailing subsurface conditions and foundation recommendations."
            ),
            parties=[Party(role="Preparer", name="GeoStrata Consulting Engineers")],
            site_address="88-96 Sandgate Road, Clayfield QLD 4011",
            project_description="Proposed eight-storey mixed-use development.",
            report_number="GSC-2024-0317",
            issue_status="Final Rev C",
            fieldwork_dates="8-19 January 2024",
            boreholes_count=6,
            max_depth_m=35.0,
            investigation_methods=["Rotary borehole", "SPT", "DCP", "Permeability test"],
            soil_profile_summary=(
                "Topsoil/fill (0.3-1.8 m) over residual clay (to 7 m) "
                "over weathered phyllite transitioning to fresh rock below 12-18 m."
            ),
            groundwater_depth_range="2.5-3.5 m bgs (stabilised)",
            design_groundwater_level="1.5 m bgs",
            site_classification_as2870="Class H1",
            design_soil_movement_mm="32 mm",
            rock_type="Phyllite (Neranleigh-Fernvale Beds)",
            rqd_range="52-92%",
            ucs_range_mpa="42-118 MPa",
            rock_mass_rating="RMR89 = 52 (Class III Fair Rock)",
            recommended_foundation_type="End-bearing bored piers 450-900 mm dia.",
            founding_level="MW phyllite, min. 3D socket",
            indicative_capacity="1,500-8,000 kN per pier",
            seismic_hazard_factor="Z = 0.05",
            liquefaction_assessment="Negligible — plastic fines, non-liquefiable.",
            key_findings=[
                "Fill/topsoil to 0.3-1.8 m must be removed prior to construction.",
                "Residual clay (Class H1) extends to 4-7 m; design soil movement 32 mm.",
                "Groundwater stabilised at 2.5-3.5 m bgs; design level 1.5 m bgs.",
                "MW-FR phyllite provides competent founding at 12-18 m depth.",
                "RQD 52-92% and UCS 42-118 MPa — strong rock.",
                "Basement excavation (6.5 m) requires retained support on all boundaries.",
            ],
            construction_considerations=[
                "Retained excavation support required — contiguous pile wall or anchored shotcrete.",
                "Design groundwater head of 4.5 m above base slab must be resisted.",
                "Exposure Class A2 concrete for all below-grade elements (AS 3600:2018).",
                "RPEQ inspection required at each pier socket prior to concreting.",
            ],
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
