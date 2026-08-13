from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field

DISCLAIMER = (
    "This is a summary tool, not advice. "
    "Verify all figures and details against the original document."
)


class DocType(str, Enum):
    # Commercial & contract
    HEAD_CONTRACT       = "head_contract"
    SUBCONTRACT         = "subcontract"
    SCOPE_OF_WORKS      = "scope_of_works"
    TENDER_SUBMISSION   = "tender_submission"
    BILL_OF_QUANTITIES  = "bill_of_quantities"
    # Payment & cost
    PROGRESS_CLAIM      = "progress_claim"
    PAYMENT_SCHEDULE    = "payment_schedule"
    TAX_INVOICE         = "tax_invoice"
    RCTI                = "rcti"
    COST_REPORT         = "cost_report"
    # Time & change
    VARIATION           = "variation"
    EOT                 = "eot"
    DELAY_CLAIM         = "delay_claim"
    # Project reporting
    PROGRESS_REPORT     = "progress_report"
    SITE_DIARY          = "site_diary"
    MEETING_MINUTES     = "meeting_minutes"
    RFI                 = "rfi"
    SUBMITTAL           = "submittal"
    # Safety & quality
    SWMS                = "swms"
    INCIDENT_REPORT     = "incident_report"
    ITP                 = "itp"
    # Technical
    GEOTECHNICAL_REPORT = "geotechnical_report"
    ENGINEERING_REPORT  = "engineering_report"
    INSPECTION_REPORT   = "inspection_report"
    # Statutory
    STATUTORY_DECLARATION   = "statutory_declaration"
    COMPLIANCE_CERTIFICATE  = "compliance_certificate"
    UNKNOWN             = "unknown"


# ── Shared value objects ───────────────────────────────────────────────────────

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


# ── Base card (Tier 1) ─────────────────────────────────────────────────────────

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


# ── Tier 2: Payment & cost ─────────────────────────────────────────────────────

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


class CostReportCard(Tier1Card):
    doc_type: DocType = DocType.COST_REPORT
    report_period: str | None = None
    project_name: str | None = None
    approved_budget: MonetaryAmount | None = None
    cost_to_date: MonetaryAmount | None = None
    forecast_final_cost: MonetaryAmount | None = None
    variance_to_budget: MonetaryAmount | None = None
    contingency_remaining: MonetaryAmount | None = None
    cost_movements: list[str] = []
    forecast_trends: list[str] = []


class BillOfQuantitiesCard(Tier1Card):
    doc_type: DocType = DocType.BILL_OF_QUANTITIES
    project_name: str | None = None
    revision: str | None = None
    total_value: MonetaryAmount | None = None
    provisional_sum_total: MonetaryAmount | None = None
    prime_cost_sum_total: MonetaryAmount | None = None
    major_sections: list[str] = []
    quantities_notes: list[str] = []


# ── Tier 2: Commercial & contract ─────────────────────────────────────────────

class ContractCard(Tier1Card):
    doc_type: DocType = DocType.HEAD_CONTRACT
    contract_type: str | None = None
    project_name: str | None = None
    contract_value: MonetaryAmount | None = None
    practical_completion_date: str | None = None
    defects_liability_period: str | None = None
    retention_rate: str | None = None
    retention_cap: str | None = None
    payment_terms_days: str | None = None
    payment_claim_dates: str | None = None
    variation_procedure: str | None = None
    eot_procedure: str | None = None
    liquidated_damages_rate: str | None = None
    insurance_requirements: list[str] = []
    key_obligations: list[str] = []


class ScopeOfWorksCard(Tier1Card):
    doc_type: DocType = DocType.SCOPE_OF_WORKS
    project_name: str | None = None
    contract_reference: str | None = None
    inclusions: list[str] = []
    exclusions: list[str] = []
    obligations: list[str] = []
    standards_referenced: list[str] = []
    deliverables: list[str] = []
    interface_requirements: list[str] = []


class TenderCard(Tier1Card):
    doc_type: DocType = DocType.TENDER_SUBMISSION
    rfq_rft_number: str | None = None
    project_name: str | None = None
    submission_deadline: str | None = None
    pricing_basis: str | None = None
    tendered_value: MonetaryAmount | None = None
    evaluation_criteria: list[str] = []
    required_deliverables: list[str] = []
    clarifications: list[str] = []
    exclusions: list[str] = []


# ── Tier 2: Time & change ──────────────────────────────────────────────────────

class DelayClaimCard(Tier1Card):
    doc_type: DocType = DocType.DELAY_CLAIM
    claim_reference: str | None = None
    delay_events: list[str] = []
    total_time_claimed_days: int | None = None
    causation_summary: str | None = None
    entitlement_basis: str | None = None
    quantum_claimed: MonetaryAmount | None = None
    supporting_records: list[str] = []


# ── Tier 2: Project reporting ──────────────────────────────────────────────────

class ProgressReportCard(Tier1Card):
    doc_type: DocType = DocType.PROGRESS_REPORT
    report_period: str | None = None
    project_name: str | None = None
    overall_progress_percent: str | None = None
    program_status: str | None = None
    cost_status: str | None = None
    milestones_achieved: list[str] = []
    milestones_upcoming: list[str] = []
    risks: list[str] = []
    open_issues: list[str] = []


class SiteDiaryCard(Tier1Card):
    doc_type: DocType = DocType.SITE_DIARY
    diary_date: str | None = None
    weather: str | None = None
    labour_on_site: str | None = None
    activities_undertaken: list[str] = []
    delays_noted: list[str] = []
    visitors: list[str] = []
    issues_noted: list[str] = []


class MeetingMinutesCard(Tier1Card):
    doc_type: DocType = DocType.MEETING_MINUTES
    meeting_date: str | None = None
    meeting_type: str | None = None
    attendees: list[str] = []
    decisions: list[str] = []
    action_items: list[str] = []
    next_meeting: str | None = None


class RFICard(Tier1Card):
    doc_type: DocType = DocType.RFI
    rfi_number: str | None = None
    discipline: str | None = None
    question_summary: str | None = None
    raised_by: str | None = None
    date_raised: str | None = None
    response_required_by: str | None = None
    response_summary: str | None = None
    status: str | None = None


class SubmittalCard(Tier1Card):
    doc_type: DocType = DocType.SUBMITTAL
    submittal_number: str | None = None
    description: str | None = None
    spec_section: str | None = None
    revision: str | None = None
    submitted_by: str | None = None
    date_submitted: str | None = None
    review_status: str | None = None
    review_comments: list[str] = []


# ── Tier 2: Safety & quality ───────────────────────────────────────────────────

class SWMSCard(Tier1Card):
    doc_type: DocType = DocType.SWMS
    work_activity: str | None = None
    high_risk_activities: list[str] = []
    hazards_identified: list[str] = []
    control_measures: list[str] = []
    ppe_required: list[str] = []
    responsible_persons: list[str] = []
    licence_requirements: list[str] = []
    review_date: str | None = None


class IncidentReportCard(Tier1Card):
    doc_type: DocType = DocType.INCIDENT_REPORT
    incident_date: str | None = None
    incident_location: str | None = None
    incident_type: str | None = None
    event_description: str | None = None
    injuries_or_damage: str | None = None
    immediate_actions: list[str] = []
    root_causes: list[str] = []
    corrective_actions: list[str] = []
    persons_involved: list[str] = []
    regulatory_notifications: list[str] = []


class ITPCard(Tier1Card):
    doc_type: DocType = DocType.ITP
    activity: str | None = None
    project_name: str | None = None
    inspection_authority: str | None = None
    overall_status: str | None = None
    hold_points: list[str] = []
    witness_points: list[str] = []
    test_results_summary: list[str] = []
    outstanding_items: list[str] = []


# ── Tier 2: Technical reports ──────────────────────────────────────────────────

class GeotechnicalReportCard(Tier1Card):
    doc_type: DocType = DocType.GEOTECHNICAL_REPORT
    site_address: str | None = None
    project_description: str | None = None
    report_number: str | None = None
    issue_status: str | None = None
    fieldwork_dates: str | None = None
    boreholes_count: int | None = None
    max_depth_m: float | None = None
    investigation_methods: list[str] = []
    soil_profile_summary: str | None = None
    groundwater_depth_range: str | None = None
    design_groundwater_level: str | None = None
    site_classification_as2870: str | None = None
    design_soil_movement_mm: str | None = None
    rock_type: str | None = None
    rqd_range: str | None = None
    ucs_range_mpa: str | None = None
    rock_mass_rating: str | None = None
    recommended_foundation_type: str | None = None
    founding_level: str | None = None
    indicative_capacity: str | None = None
    seismic_hazard_factor: str | None = None
    liquefaction_assessment: str | None = None
    key_findings: list[str] = []
    construction_considerations: list[str] = []


# ── Registry: doc_type → card class (used for DB deserialisation) ─────────────

CARD_CLASS_REGISTRY: dict[str, type[Tier1Card]] = {
    DocType.HEAD_CONTRACT.value:      ContractCard,
    DocType.SUBCONTRACT.value:        ContractCard,
    DocType.SCOPE_OF_WORKS.value:     ScopeOfWorksCard,
    DocType.TENDER_SUBMISSION.value:  TenderCard,
    DocType.BILL_OF_QUANTITIES.value: BillOfQuantitiesCard,
    DocType.PROGRESS_CLAIM.value:     ProgressClaimCard,
    DocType.COST_REPORT.value:        CostReportCard,
    DocType.VARIATION.value:          Tier1Card,
    DocType.EOT.value:                Tier1Card,
    DocType.DELAY_CLAIM.value:        DelayClaimCard,
    DocType.PROGRESS_REPORT.value:    ProgressReportCard,
    DocType.SITE_DIARY.value:         SiteDiaryCard,
    DocType.MEETING_MINUTES.value:    MeetingMinutesCard,
    DocType.RFI.value:                RFICard,
    DocType.SUBMITTAL.value:          SubmittalCard,
    DocType.SWMS.value:               SWMSCard,
    DocType.INCIDENT_REPORT.value:    IncidentReportCard,
    DocType.ITP.value:                ITPCard,
    DocType.GEOTECHNICAL_REPORT.value: GeotechnicalReportCard,
    DocType.ENGINEERING_REPORT.value: GeotechnicalReportCard,
    DocType.INSPECTION_REPORT.value:  Tier1Card,
    DocType.PAYMENT_SCHEDULE.value:   Tier1Card,
    DocType.TAX_INVOICE.value:        Tier1Card,
    DocType.RCTI.value:               Tier1Card,
    DocType.STATUTORY_DECLARATION.value: Tier1Card,
    DocType.COMPLIANCE_CERTIFICATE.value: Tier1Card,
}


# ── ProcessedDocument ─────────────────────────────────────────────────────────

class ProcessedDocument(BaseModel):
    id: str
    filename: str
    processed_at: str
    card: (
        ContractCard | ScopeOfWorksCard | TenderCard | BillOfQuantitiesCard |
        ProgressClaimCard | CostReportCard | DelayClaimCard |
        ProgressReportCard | SiteDiaryCard | MeetingMinutesCard |
        RFICard | SubmittalCard | SWMSCard | IncidentReportCard | ITPCard |
        GeotechnicalReportCard | Tier1Card
    )
