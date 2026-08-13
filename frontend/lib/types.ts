export type DocType =
  // Commercial & contract
  | "head_contract"
  | "subcontract"
  | "scope_of_works"
  | "tender_submission"
  | "bill_of_quantities"
  // Payment & cost
  | "progress_claim"
  | "payment_schedule"
  | "tax_invoice"
  | "rcti"
  | "cost_report"
  // Time & change
  | "variation"
  | "eot"
  | "delay_claim"
  // Project reporting
  | "progress_report"
  | "site_diary"
  | "meeting_minutes"
  | "rfi"
  | "submittal"
  // Safety & quality
  | "swms"
  | "incident_report"
  | "itp"
  // Technical
  | "geotechnical_report"
  | "engineering_report"
  | "inspection_report"
  // Statutory
  | "statutory_declaration"
  | "compliance_certificate"
  | "unknown";

// ── Shared value objects ───────────────────────────────────────────────────────

export interface Party {
  role: string;
  name?: string;
  abn?: string;
}

export interface DateRef {
  label: string;
  value: string;
  source_text: string;
}

export interface MonetaryAmount {
  label: string;
  amount?: number;
  currency: string;
  source_text: string;
}

export interface Flag {
  observation: string;
  source_text: string;
  severity: "info" | "review";
}

export interface RefNumber {
  label: string;
  value: string;
}

// ── Base card ─────────────────────────────────────────────────────────────────

export interface Tier1Card {
  doc_type: DocType;
  confidence: number;
  parties: Party[];
  dates: DateRef[];
  monetary_amounts: MonetaryAmount[];
  reference_numbers: RefNumber[];
  plain_summary: string;
  notable_observations: Flag[];
  disclaimer: string;
}

// ── Payment & cost ─────────────────────────────────────────────────────────────

export interface ProgressClaimCard extends Tier1Card {
  doc_type: "progress_claim";
  claim_period?: string;
  work_completed_to_date?: MonetaryAmount;
  previously_claimed?: MonetaryAmount;
  this_claim?: MonetaryAmount;
  retention_amount?: MonetaryAmount;
  retention_percent?: string;
  gst_amount?: MonetaryAmount;
  total_with_gst?: MonetaryAmount;
  contract_reference?: string;
  qbcc_form_number?: string;
}

export interface CostReportCard extends Tier1Card {
  doc_type: "cost_report";
  report_period?: string;
  project_name?: string;
  approved_budget?: MonetaryAmount;
  cost_to_date?: MonetaryAmount;
  forecast_final_cost?: MonetaryAmount;
  variance_to_budget?: MonetaryAmount;
  contingency_remaining?: MonetaryAmount;
  cost_movements: string[];
  forecast_trends: string[];
}

export interface BillOfQuantitiesCard extends Tier1Card {
  doc_type: "bill_of_quantities";
  project_name?: string;
  revision?: string;
  total_value?: MonetaryAmount;
  provisional_sum_total?: MonetaryAmount;
  prime_cost_sum_total?: MonetaryAmount;
  major_sections: string[];
  quantities_notes: string[];
}

// ── Commercial & contract ──────────────────────────────────────────────────────

export interface ContractCard extends Tier1Card {
  doc_type: "head_contract" | "subcontract";
  contract_type?: string;
  project_name?: string;
  contract_value?: MonetaryAmount;
  practical_completion_date?: string;
  defects_liability_period?: string;
  retention_rate?: string;
  retention_cap?: string;
  payment_terms_days?: string;
  payment_claim_dates?: string;
  variation_procedure?: string;
  eot_procedure?: string;
  liquidated_damages_rate?: string;
  insurance_requirements: string[];
  key_obligations: string[];
}

export interface ScopeOfWorksCard extends Tier1Card {
  doc_type: "scope_of_works";
  project_name?: string;
  contract_reference?: string;
  inclusions: string[];
  exclusions: string[];
  obligations: string[];
  standards_referenced: string[];
  deliverables: string[];
  interface_requirements: string[];
}

export interface TenderCard extends Tier1Card {
  doc_type: "tender_submission";
  rfq_rft_number?: string;
  project_name?: string;
  submission_deadline?: string;
  pricing_basis?: string;
  tendered_value?: MonetaryAmount;
  evaluation_criteria: string[];
  required_deliverables: string[];
  clarifications: string[];
  exclusions: string[];
}

// ── Time & change ─────────────────────────────────────────────────────────────

export interface DelayClaimCard extends Tier1Card {
  doc_type: "delay_claim";
  claim_reference?: string;
  delay_events: string[];
  total_time_claimed_days?: number;
  causation_summary?: string;
  entitlement_basis?: string;
  quantum_claimed?: MonetaryAmount;
  supporting_records: string[];
}

// ── Project reporting ─────────────────────────────────────────────────────────

export interface ProgressReportCard extends Tier1Card {
  doc_type: "progress_report";
  report_period?: string;
  project_name?: string;
  overall_progress_percent?: string;
  program_status?: string;
  cost_status?: string;
  milestones_achieved: string[];
  milestones_upcoming: string[];
  risks: string[];
  open_issues: string[];
}

export interface SiteDiaryCard extends Tier1Card {
  doc_type: "site_diary";
  diary_date?: string;
  weather?: string;
  labour_on_site?: string;
  activities_undertaken: string[];
  delays_noted: string[];
  visitors: string[];
  issues_noted: string[];
}

export interface MeetingMinutesCard extends Tier1Card {
  doc_type: "meeting_minutes";
  meeting_date?: string;
  meeting_type?: string;
  attendees: string[];
  decisions: string[];
  action_items: string[];
  next_meeting?: string;
}

export interface RFICard extends Tier1Card {
  doc_type: "rfi";
  rfi_number?: string;
  discipline?: string;
  question_summary?: string;
  raised_by?: string;
  date_raised?: string;
  response_required_by?: string;
  response_summary?: string;
  status?: string;
}

export interface SubmittalCard extends Tier1Card {
  doc_type: "submittal";
  submittal_number?: string;
  description?: string;
  spec_section?: string;
  revision?: string;
  submitted_by?: string;
  date_submitted?: string;
  review_status?: string;
  review_comments: string[];
}

// ── Safety & quality ──────────────────────────────────────────────────────────

export interface SWMSCard extends Tier1Card {
  doc_type: "swms";
  work_activity?: string;
  high_risk_activities: string[];
  hazards_identified: string[];
  control_measures: string[];
  ppe_required: string[];
  responsible_persons: string[];
  licence_requirements: string[];
  review_date?: string;
}

export interface IncidentReportCard extends Tier1Card {
  doc_type: "incident_report";
  incident_date?: string;
  incident_location?: string;
  incident_type?: string;
  event_description?: string;
  injuries_or_damage?: string;
  immediate_actions: string[];
  root_causes: string[];
  corrective_actions: string[];
  persons_involved: string[];
  regulatory_notifications: string[];
}

export interface ITPCard extends Tier1Card {
  doc_type: "itp";
  activity?: string;
  project_name?: string;
  inspection_authority?: string;
  overall_status?: string;
  hold_points: string[];
  witness_points: string[];
  test_results_summary: string[];
  outstanding_items: string[];
}

// ── Technical reports ─────────────────────────────────────────────────────────

export interface GeotechnicalReportCard extends Tier1Card {
  doc_type: "geotechnical_report" | "engineering_report";
  site_address?: string;
  project_description?: string;
  report_number?: string;
  issue_status?: string;
  fieldwork_dates?: string;
  boreholes_count?: number;
  max_depth_m?: number;
  investigation_methods: string[];
  soil_profile_summary?: string;
  groundwater_depth_range?: string;
  design_groundwater_level?: string;
  site_classification_as2870?: string;
  design_soil_movement_mm?: string;
  rock_type?: string;
  rqd_range?: string;
  ucs_range_mpa?: string;
  rock_mass_rating?: string;
  recommended_foundation_type?: string;
  founding_level?: string;
  indicative_capacity?: string;
  seismic_hazard_factor?: string;
  liquefaction_assessment?: string;
  key_findings: string[];
  construction_considerations: string[];
}

// ── Union & type guards ───────────────────────────────────────────────────────

export type SummaryCard =
  | ContractCard
  | ScopeOfWorksCard
  | TenderCard
  | BillOfQuantitiesCard
  | ProgressClaimCard
  | CostReportCard
  | DelayClaimCard
  | ProgressReportCard
  | SiteDiaryCard
  | MeetingMinutesCard
  | RFICard
  | SubmittalCard
  | SWMSCard
  | IncidentReportCard
  | ITPCard
  | GeotechnicalReportCard
  | Tier1Card;

export interface ProcessedDocument {
  id: string;
  filename: string;
  processed_at: string;
  card: SummaryCard;
}

export function isProgressClaim(card: SummaryCard): card is ProgressClaimCard {
  return card.doc_type === "progress_claim";
}
export function isGeotechnical(card: SummaryCard): card is GeotechnicalReportCard {
  return card.doc_type === "geotechnical_report" || card.doc_type === "engineering_report";
}
export function isContract(card: SummaryCard): card is ContractCard {
  return card.doc_type === "head_contract" || card.doc_type === "subcontract";
}
export function isScopeOfWorks(card: SummaryCard): card is ScopeOfWorksCard {
  return card.doc_type === "scope_of_works";
}
export function isTender(card: SummaryCard): card is TenderCard {
  return card.doc_type === "tender_submission";
}
export function isBOQ(card: SummaryCard): card is BillOfQuantitiesCard {
  return card.doc_type === "bill_of_quantities";
}
export function isCostReport(card: SummaryCard): card is CostReportCard {
  return card.doc_type === "cost_report";
}
export function isDelayClaim(card: SummaryCard): card is DelayClaimCard {
  return card.doc_type === "delay_claim";
}
export function isProgressReport(card: SummaryCard): card is ProgressReportCard {
  return card.doc_type === "progress_report";
}
export function isSiteDiary(card: SummaryCard): card is SiteDiaryCard {
  return card.doc_type === "site_diary";
}
export function isMeetingMinutes(card: SummaryCard): card is MeetingMinutesCard {
  return card.doc_type === "meeting_minutes";
}
export function isRFI(card: SummaryCard): card is RFICard {
  return card.doc_type === "rfi";
}
export function isSubmittal(card: SummaryCard): card is SubmittalCard {
  return card.doc_type === "submittal";
}
export function isSWMS(card: SummaryCard): card is SWMSCard {
  return card.doc_type === "swms";
}
export function isIncidentReport(card: SummaryCard): card is IncidentReportCard {
  return card.doc_type === "incident_report";
}
export function isITP(card: SummaryCard): card is ITPCard {
  return card.doc_type === "itp";
}
