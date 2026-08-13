from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard,
    GeotechnicalReportCard, ContractCard, ScopeOfWorksCard, TenderCard,
    BillOfQuantitiesCard, CostReportCard, DelayClaimCard, ProgressReportCard,
    SiteDiaryCard, MeetingMinutesCard, RFICard, SubmittalCard,
    SWMSCard, IncidentReportCard, ITPCard, DISCLAIMER,
)

_FIREWALL = (
    "Never assert legal validity, compliance, contractual obligation, "
    "or liability. Surface only what the document explicitly states."
)

_BASE = (
    "Extract a structured summary. Begin plain_summary with 'The document states' "
    "or 'The document is'. notable_observations must phrase findings as document "
    "observations, not instructions. "
)

_INSTRUCTIONS: dict[DocType, tuple[type, str, int]] = {
    # (card_class, instruction, max_chars)

    DocType.HEAD_CONTRACT: (ContractCard, _BASE + (
        "This is a head construction contract. Extract: contract_type (lump sum/cost plus etc), "
        "project_name, contract_value, practical_completion_date, defects_liability_period, "
        "retention_rate, retention_cap, payment_terms_days, payment_claim_dates, "
        "variation_procedure (brief), eot_procedure (brief), liquidated_damages_rate, "
        "insurance_requirements (list), key_obligations (list, 5-8 items). " + _FIREWALL
    ), 14000),

    DocType.SUBCONTRACT: (ContractCard, _BASE + (
        "This is a subcontract agreement. Extract: contract_type, project_name, contract_value, "
        "practical_completion_date, defects_liability_period, retention_rate, retention_cap, "
        "payment_terms_days, payment_claim_dates, variation_procedure (brief), "
        "eot_procedure (brief), liquidated_damages_rate, insurance_requirements (list), "
        "key_obligations (list, 5-8 items). " + _FIREWALL
    ), 14000),

    DocType.SCOPE_OF_WORKS: (ScopeOfWorksCard, _BASE + (
        "This is a specification or scope of works. Extract: project_name, contract_reference, "
        "inclusions (list, thorough), exclusions (list), obligations (list), "
        "standards_referenced (list of codes/standards named), deliverables (list), "
        "interface_requirements (list). " + _FIREWALL
    ), 14000),

    DocType.TENDER_SUBMISSION: (TenderCard, _BASE + (
        "This is a tender or bid submission (or RFT). Extract: rfq_rft_number, project_name, "
        "submission_deadline, pricing_basis (lump sum / schedule of rates etc), tendered_value, "
        "evaluation_criteria (list), required_deliverables (list), "
        "clarifications (list of any clarifications or qualifications stated), "
        "exclusions (list). " + _FIREWALL
    ), 12000),

    DocType.BILL_OF_QUANTITIES: (BillOfQuantitiesCard, _BASE + (
        "This is a Bill of Quantities (BOQ). Extract: project_name, revision, total_value, "
        "provisional_sum_total, prime_cost_sum_total, "
        "major_sections (list — each entry: trade section name and value, e.g. 'Concrete works: $1.2M'), "
        "quantities_notes (list of any notes, assumptions, or exclusions stated). " + _FIREWALL
    ), 14000),

    DocType.COST_REPORT: (CostReportCard, _BASE + (
        "This is a cost report or cost-to-complete financial report. Extract: report_period, "
        "project_name, approved_budget, cost_to_date, forecast_final_cost, variance_to_budget, "
        "contingency_remaining, cost_movements (list of significant cost movements or variances "
        "described in the report), forecast_trends (list of forecast commentary). " + _FIREWALL
    ), 12000),

    DocType.DELAY_CLAIM: (DelayClaimCard, _BASE + (
        "This is a delay, disruption, or latent conditions claim. Extract: claim_reference, "
        "delay_events (list — each event with date and brief description), "
        "total_time_claimed_days (integer), causation_summary (narrative), "
        "entitlement_basis (contractual basis stated), quantum_claimed, "
        "supporting_records (list of records or evidence referenced). " + _FIREWALL
    ), 14000),

    DocType.PROGRESS_REPORT: (ProgressReportCard, _BASE + (
        "This is a monthly or project progress report. Extract: report_period, project_name, "
        "overall_progress_percent, program_status (on programme / X days behind etc), "
        "cost_status (brief), milestones_achieved (list), milestones_upcoming (list), "
        "risks (list), open_issues (list). " + _FIREWALL
    ), 12000),

    DocType.SITE_DIARY: (SiteDiaryCard, _BASE + (
        "This is a site diary or daily site report. Extract: diary_date (or date range), "
        "weather, labour_on_site (summary of trades and numbers), "
        "activities_undertaken (list), delays_noted (list), "
        "visitors (list), issues_noted (list). " + _FIREWALL
    ), 8000),

    DocType.MEETING_MINUTES: (MeetingMinutesCard, _BASE + (
        "These are meeting minutes. Extract: meeting_date, meeting_type, "
        "attendees (list — name and org), decisions (list — full decision text), "
        "action_items (list — include owner and due date if stated), next_meeting. " + _FIREWALL
    ), 10000),

    DocType.RFI: (RFICard, _BASE + (
        "This is a Request for Information (RFI). Extract: rfi_number, discipline, "
        "question_summary (the full question distilled), raised_by, date_raised, "
        "response_required_by, response_summary (if a response is present), status. " + _FIREWALL
    ), 8000),

    DocType.SUBMITTAL: (SubmittalCard, _BASE + (
        "This is a submittal or shop-drawing transmittal. Extract: submittal_number, "
        "description (what is being submitted), spec_section, revision, submitted_by, "
        "date_submitted, review_status (Approved/Approved with Comments/Rejected/Pending), "
        "review_comments (list of specific review comments if present). " + _FIREWALL
    ), 8000),

    DocType.SWMS: (SWMSCard, _BASE + (
        "This is a Safe Work Method Statement (SWMS). Extract: work_activity (overall activity), "
        "high_risk_activities (list of HRCW activities identified), "
        "hazards_identified (list), control_measures (list — hierarchy of controls), "
        "ppe_required (list), responsible_persons (list — PCBU, supervisor, workers), "
        "licence_requirements (list of licences or tickets required), review_date. " + _FIREWALL
    ), 12000),

    DocType.INCIDENT_REPORT: (IncidentReportCard, _BASE + (
        "This is an incident or safety report. Extract: incident_date, incident_location, "
        "incident_type (near miss / first aid / LTI / property damage etc), "
        "event_description (factual account), injuries_or_damage (as stated), "
        "immediate_actions (list), root_causes (list), corrective_actions (list — with owner "
        "and due date if stated), persons_involved (list — role only, no PII beyond stated), "
        "regulatory_notifications (list of authorities notified). " + _FIREWALL
    ), 10000),

    DocType.ITP: (ITPCard, _BASE + (
        "This is an Inspection and Test Plan (ITP) or quality report. Extract: activity, "
        "project_name, inspection_authority, overall_status, "
        "hold_points (list — each hold point description and status), "
        "witness_points (list), test_results_summary (list of test results stated), "
        "outstanding_items (list of incomplete or failed items). " + _FIREWALL
    ), 12000),
}

_GEOTECHNICAL_TYPES = {DocType.GEOTECHNICAL_REPORT, DocType.ENGINEERING_REPORT}


def summarise_document(
    text: str,
    classification: DocClassification,
    provider: LLMProvider,
) -> Tier1Card:
    doc_type = classification.doc_type
    try:
        if doc_type == DocType.PROGRESS_CLAIM:
            card = provider.summarise_progress_claim(text)
        elif doc_type in _GEOTECHNICAL_TYPES:
            card = provider.summarise_geotechnical(text)
        elif doc_type in _INSTRUCTIONS:
            schema_class, instruction, max_chars = _INSTRUCTIONS[doc_type]
            card = provider.summarise_structured(text, schema_class, instruction, max_chars)
        else:
            card = provider.summarise_tier1(text)
    except Exception:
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
