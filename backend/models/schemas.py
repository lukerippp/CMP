from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field

DISCLAIMER = (
    "This is a summary tool, not advice. "
    "Verify all figures and details against the original document."
)


class DocType(str, Enum):
    PROGRESS_CLAIM = "progress_claim"
    PAYMENT_SCHEDULE = "payment_schedule"
    TAX_INVOICE = "tax_invoice"
    RCTI = "rcti"
    SUBCONTRACT = "subcontract"
    VARIATION = "variation"
    EOT = "eot"
    STATUTORY_DECLARATION = "statutory_declaration"
    COMPLIANCE_CERTIFICATE = "compliance_certificate"
    UNKNOWN = "unknown"


class Party(BaseModel):
    role: str
    name: str | None = None
    abn: str | None = None


class DateRef(BaseModel):
    label: str
    value: str
    source_text: str


class MonetaryAmount(BaseModel):
    label: str
    amount: float | None = None
    currency: str = "AUD"
    source_text: str


class Flag(BaseModel):
    observation: str
    source_text: str
    severity: Literal["info", "review"] = "info"


class RefNumber(BaseModel):
    label: str
    value: str


class DocClassification(BaseModel):
    doc_type: DocType
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


class Tier1Card(BaseModel):
    doc_type: DocType = DocType.UNKNOWN
    confidence: float = 0.0
    parties: list[Party] = []
    dates: list[DateRef] = []
    monetary_amounts: list[MonetaryAmount] = []
    reference_numbers: list[RefNumber] = []
    plain_summary: str = ""
    notable_observations: list[Flag] = []
    disclaimer: str = DISCLAIMER


class ProgressClaimCard(Tier1Card):
    doc_type: DocType = DocType.PROGRESS_CLAIM
    claim_period: str | None = None
    work_completed_to_date: MonetaryAmount | None = None
    previously_claimed: MonetaryAmount | None = None
    this_claim: MonetaryAmount | None = None
    retention_amount: MonetaryAmount | None = None
    retention_percent: str | None = None
    gst_amount: MonetaryAmount | None = None
    total_with_gst: MonetaryAmount | None = None
    contract_reference: str | None = None
    qbcc_form_number: str | None = None


class ProcessedDocument(BaseModel):
    id: str
    filename: str
    processed_at: str
    card: ProgressClaimCard | Tier1Card
