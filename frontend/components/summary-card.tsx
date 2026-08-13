import {
  SummaryCard as SummaryCardType,
  MonetaryAmount,
  isProgressClaim, isGeotechnical, isContract, isScopeOfWorks, isTender,
  isBOQ, isCostReport, isDelayClaim, isProgressReport, isSiteDiary,
  isMeetingMinutes, isRFI, isSubmittal, isSWMS, isIncidentReport, isITP,
  ContractCard, ScopeOfWorksCard, TenderCard, BillOfQuantitiesCard,
  CostReportCard, DelayClaimCard, ProgressReportCard, SiteDiaryCard,
  MeetingMinutesCard, RFICard, SubmittalCard, SWMSCard, IncidentReportCard,
  ITPCard, GeotechnicalReportCard,
} from "@/lib/types";
import { FlagsPanel } from "./flags-panel";

// ── Shared primitives ─────────────────────────────────────────────────────────

function AmountRow({ a }: { a: MonetaryAmount }) {
  return (
    <div className="flex justify-between py-1 text-sm border-b" style={{ borderColor: "var(--ks-rule)" }}>
      <span style={{ color: "var(--ks-muted)" }}>{a.label}</span>
      <span style={{ color: "var(--ks-champagne)" }}>
        {a.amount != null
          ? `$${a.amount.toLocaleString("en-AU", { minimumFractionDigits: 2 })}`
          : "—"}
      </span>
    </div>
  );
}

function KVRow({ label, value }: { label: string; value?: string | number | null }) {
  if (value == null || value === "") return null;
  return (
    <div className="flex justify-between text-sm py-1 border-b" style={{ borderColor: "var(--ks-rule)" }}>
      <span style={{ color: "var(--ks-muted)", flexShrink: 0, marginRight: "1rem" }}>{label}</span>
      <span style={{ color: "var(--ks-champagne)", textAlign: "right" }}>{value}</span>
    </div>
  );
}

function SubHead({ title }: { title: string }) {
  return (
    <h4 className="text-xs font-mono uppercase tracking-widest mt-4 mb-1" style={{ color: "var(--ks-gold-deep)" }}>
      {title}
    </h4>
  );
}

function BulletList({ items, color = "var(--ks-text)" }: { items?: string[]; color?: string }) {
  if (!items || items.length === 0) return null;
  return (
    <ul className="flex flex-col gap-1 mt-1">
      {items.map((item, i) => (
        <li key={i} className="flex gap-2 text-sm">
          <span style={{ color: "var(--ks-gold-deep)", flexShrink: 0 }}>·</span>
          <span style={{ color }}>{item}</span>
        </li>
      ))}
    </ul>
  );
}

function DetailShell({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded p-3 flex flex-col gap-0.5"
      style={{ background: "var(--ks-graphite)", border: "1px solid var(--ks-rule-strong)" }}>
      <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-gold)" }}>
        {title}
      </h3>
      {children}
    </section>
  );
}

// ── Tier-2 detail blocks ──────────────────────────────────────────────────────

function ProgressClaimDetail({ card }: { card: import("@/lib/types").ProgressClaimCard }) {
  const c = card;
  return (
    <DetailShell title="Progress Claim Detail">
      {c.claim_period && (
        <p className="text-sm mb-2" style={{ color: "var(--ks-muted)" }}>
          Period: <span style={{ color: "var(--ks-text)" }}>{c.claim_period}</span>
        </p>
      )}
      {c.work_completed_to_date && <AmountRow a={c.work_completed_to_date} />}
      {c.previously_claimed && <AmountRow a={c.previously_claimed} />}
      {c.this_claim && <AmountRow a={c.this_claim} />}
      {c.retention_amount && <AmountRow a={c.retention_amount} />}
      {c.retention_percent && <KVRow label="Retention rate" value={c.retention_percent} />}
      {c.gst_amount && <AmountRow a={c.gst_amount} />}
      {c.total_with_gst && (
        <div className="flex justify-between py-2 text-sm font-semibold mt-1"
          style={{ color: "var(--ks-champagne)", borderTop: "1px solid var(--ks-rule-strong)" }}>
          <span>{c.total_with_gst.label}</span>
          <span>{c.total_with_gst.amount != null
            ? `$${c.total_with_gst.amount.toLocaleString("en-AU", { minimumFractionDigits: 2 })}`
            : "—"}</span>
        </div>
      )}
      {(c.contract_reference || c.qbcc_form_number) && (
        <div className="mt-2 flex flex-col gap-1">
          {c.contract_reference && <p className="text-xs" style={{ color: "var(--ks-muted)" }}>Contract ref: {c.contract_reference}</p>}
          {c.qbcc_form_number && <p className="text-xs" style={{ color: "var(--ks-muted)" }}>QBCC Form: {c.qbcc_form_number}</p>}
        </div>
      )}
    </DetailShell>
  );
}

function ContractDetail({ card }: { card: ContractCard }) {
  return (
    <DetailShell title="Contract Detail">
      <KVRow label="Contract type" value={card.contract_type} />
      <KVRow label="Project" value={card.project_name} />
      {card.contract_value && <AmountRow a={card.contract_value} />}
      <SubHead title="Key Dates & Periods" />
      <KVRow label="Practical completion" value={card.practical_completion_date} />
      <KVRow label="Defects liability period" value={card.defects_liability_period} />
      <SubHead title="Payment" />
      <KVRow label="Payment terms" value={card.payment_terms_days} />
      <KVRow label="Claim dates" value={card.payment_claim_dates} />
      <KVRow label="Retention rate" value={card.retention_rate} />
      <KVRow label="Retention cap" value={card.retention_cap} />
      <SubHead title="Procedures" />
      <KVRow label="Variation procedure" value={card.variation_procedure} />
      <KVRow label="EOT procedure" value={card.eot_procedure} />
      <KVRow label="Liquidated damages" value={card.liquidated_damages_rate} />
      {card.insurance_requirements?.length > 0 && (<><SubHead title="Insurance Requirements" /><BulletList items={card.insurance_requirements} /></>)}
      {card.key_obligations?.length > 0 && (<><SubHead title="Key Obligations" /><BulletList items={card.key_obligations} /></>)}
    </DetailShell>
  );
}

function ScopeDetail({ card }: { card: ScopeOfWorksCard }) {
  return (
    <DetailShell title="Scope of Works Detail">
      <KVRow label="Project" value={card.project_name} />
      <KVRow label="Contract ref" value={card.contract_reference} />
      {card.inclusions?.length > 0 && (<><SubHead title="Inclusions" /><BulletList items={card.inclusions} /></>)}
      {card.exclusions?.length > 0 && (<><SubHead title="Exclusions" /><BulletList items={card.exclusions} color="var(--ks-muted)" /></>)}
      {card.obligations?.length > 0 && (<><SubHead title="Obligations" /><BulletList items={card.obligations} /></>)}
      {card.standards_referenced?.length > 0 && (<><SubHead title="Standards Referenced" /><BulletList items={card.standards_referenced} /></>)}
      {card.deliverables?.length > 0 && (<><SubHead title="Deliverables" /><BulletList items={card.deliverables} /></>)}
      {card.interface_requirements?.length > 0 && (<><SubHead title="Interface Requirements" /><BulletList items={card.interface_requirements} /></>)}
    </DetailShell>
  );
}

function TenderDetail({ card }: { card: TenderCard }) {
  return (
    <DetailShell title="Tender Detail">
      <KVRow label="RFQ/RFT No." value={card.rfq_rft_number} />
      <KVRow label="Project" value={card.project_name} />
      <KVRow label="Submission deadline" value={card.submission_deadline} />
      <KVRow label="Pricing basis" value={card.pricing_basis} />
      {card.tendered_value && <AmountRow a={card.tendered_value} />}
      {card.evaluation_criteria?.length > 0 && (<><SubHead title="Evaluation Criteria" /><BulletList items={card.evaluation_criteria} /></>)}
      {card.required_deliverables?.length > 0 && (<><SubHead title="Required Deliverables" /><BulletList items={card.required_deliverables} /></>)}
      {card.clarifications?.length > 0 && (<><SubHead title="Clarifications / Qualifications" /><BulletList items={card.clarifications} /></>)}
      {card.exclusions?.length > 0 && (<><SubHead title="Exclusions" /><BulletList items={card.exclusions} color="var(--ks-muted)" /></>)}
    </DetailShell>
  );
}

function BOQDetail({ card }: { card: BillOfQuantitiesCard }) {
  return (
    <DetailShell title="Bill of Quantities Detail">
      <KVRow label="Project" value={card.project_name} />
      <KVRow label="Revision" value={card.revision} />
      {card.total_value && <AmountRow a={card.total_value} />}
      {card.provisional_sum_total && <AmountRow a={card.provisional_sum_total} />}
      {card.prime_cost_sum_total && <AmountRow a={card.prime_cost_sum_total} />}
      {card.major_sections?.length > 0 && (<><SubHead title="Major Trade Sections" /><BulletList items={card.major_sections} /></>)}
      {card.quantities_notes?.length > 0 && (<><SubHead title="Notes & Assumptions" /><BulletList items={card.quantities_notes} color="var(--ks-muted)" /></>)}
    </DetailShell>
  );
}

function CostReportDetail({ card }: { card: CostReportCard }) {
  return (
    <DetailShell title="Cost Report Detail">
      <KVRow label="Period" value={card.report_period} />
      <KVRow label="Project" value={card.project_name} />
      {card.approved_budget && <AmountRow a={card.approved_budget} />}
      {card.cost_to_date && <AmountRow a={card.cost_to_date} />}
      {card.forecast_final_cost && <AmountRow a={card.forecast_final_cost} />}
      {card.variance_to_budget && <AmountRow a={card.variance_to_budget} />}
      {card.contingency_remaining && <AmountRow a={card.contingency_remaining} />}
      {card.cost_movements?.length > 0 && (<><SubHead title="Significant Cost Movements" /><BulletList items={card.cost_movements} /></>)}
      {card.forecast_trends?.length > 0 && (<><SubHead title="Forecast Commentary" /><BulletList items={card.forecast_trends} color="var(--ks-muted)" /></>)}
    </DetailShell>
  );
}

function DelayClaimDetail({ card }: { card: DelayClaimCard }) {
  return (
    <DetailShell title="Delay Claim Detail">
      <KVRow label="Claim reference" value={card.claim_reference} />
      <KVRow label="Total time claimed" value={card.total_time_claimed_days != null ? `${card.total_time_claimed_days} days` : null} />
      {card.quantum_claimed && <AmountRow a={card.quantum_claimed} />}
      {card.delay_events?.length > 0 && (<><SubHead title="Delay Events" /><BulletList items={card.delay_events} /></>)}
      {card.causation_summary && (
        <><SubHead title="Causation" /><p className="text-sm" style={{ color: "var(--ks-text)" }}>{card.causation_summary}</p></>
      )}
      {card.entitlement_basis && (
        <><SubHead title="Entitlement Basis" /><p className="text-sm" style={{ color: "var(--ks-muted)" }}>{card.entitlement_basis}</p></>
      )}
      {card.supporting_records?.length > 0 && (<><SubHead title="Supporting Records" /><BulletList items={card.supporting_records} color="var(--ks-muted)" /></>)}
    </DetailShell>
  );
}

function ProgressReportDetail({ card }: { card: ProgressReportCard }) {
  return (
    <DetailShell title="Progress Report Detail">
      <KVRow label="Period" value={card.report_period} />
      <KVRow label="Project" value={card.project_name} />
      <KVRow label="Overall progress" value={card.overall_progress_percent} />
      <KVRow label="Programme status" value={card.program_status} />
      <KVRow label="Cost status" value={card.cost_status} />
      {card.milestones_achieved?.length > 0 && (<><SubHead title="Milestones Achieved" /><BulletList items={card.milestones_achieved} /></>)}
      {card.milestones_upcoming?.length > 0 && (<><SubHead title="Upcoming Milestones" /><BulletList items={card.milestones_upcoming} color="var(--ks-muted)" /></>)}
      {card.risks?.length > 0 && (<><SubHead title="Risks" /><BulletList items={card.risks} color="var(--ks-warning)" /></>)}
      {card.open_issues?.length > 0 && (<><SubHead title="Open Issues" /><BulletList items={card.open_issues} /></>)}
    </DetailShell>
  );
}

function SiteDiaryDetail({ card }: { card: SiteDiaryCard }) {
  return (
    <DetailShell title="Site Diary Detail">
      <KVRow label="Date" value={card.diary_date} />
      <KVRow label="Weather" value={card.weather} />
      <KVRow label="Labour on site" value={card.labour_on_site} />
      {card.activities_undertaken?.length > 0 && (<><SubHead title="Activities Undertaken" /><BulletList items={card.activities_undertaken} /></>)}
      {card.delays_noted?.length > 0 && (<><SubHead title="Delays Noted" /><BulletList items={card.delays_noted} color="var(--ks-warning)" /></>)}
      {card.visitors?.length > 0 && (<><SubHead title="Visitors" /><BulletList items={card.visitors} color="var(--ks-muted)" /></>)}
      {card.issues_noted?.length > 0 && (<><SubHead title="Issues Noted" /><BulletList items={card.issues_noted} /></>)}
    </DetailShell>
  );
}

function MeetingMinutesDetail({ card }: { card: MeetingMinutesCard }) {
  return (
    <DetailShell title="Meeting Minutes Detail">
      <KVRow label="Date" value={card.meeting_date} />
      <KVRow label="Meeting type" value={card.meeting_type} />
      <KVRow label="Next meeting" value={card.next_meeting} />
      {card.attendees?.length > 0 && (<><SubHead title="Attendees" /><BulletList items={card.attendees} color="var(--ks-muted)" /></>)}
      {card.decisions?.length > 0 && (<><SubHead title="Decisions" /><BulletList items={card.decisions} /></>)}
      {card.action_items?.length > 0 && (<><SubHead title="Action Items" /><BulletList items={card.action_items} color="var(--ks-champagne)" /></>)}
    </DetailShell>
  );
}

function RFIDetail({ card }: { card: RFICard }) {
  return (
    <DetailShell title="RFI Detail">
      <KVRow label="RFI No." value={card.rfi_number} />
      <KVRow label="Discipline" value={card.discipline} />
      <KVRow label="Status" value={card.status} />
      <KVRow label="Raised by" value={card.raised_by} />
      <KVRow label="Date raised" value={card.date_raised} />
      <KVRow label="Response required by" value={card.response_required_by} />
      {card.question_summary && (
        <><SubHead title="Question" /><p className="text-sm" style={{ color: "var(--ks-text)" }}>{card.question_summary}</p></>
      )}
      {card.response_summary && (
        <><SubHead title="Response" /><p className="text-sm" style={{ color: "var(--ks-muted)" }}>{card.response_summary}</p></>
      )}
    </DetailShell>
  );
}

function SubmittalDetail({ card }: { card: SubmittalCard }) {
  return (
    <DetailShell title="Submittal Detail">
      <KVRow label="Submittal No." value={card.submittal_number} />
      <KVRow label="Description" value={card.description} />
      <KVRow label="Spec section" value={card.spec_section} />
      <KVRow label="Revision" value={card.revision} />
      <KVRow label="Submitted by" value={card.submitted_by} />
      <KVRow label="Date submitted" value={card.date_submitted} />
      <KVRow label="Review status" value={card.review_status} />
      {card.review_comments?.length > 0 && (<><SubHead title="Review Comments" /><BulletList items={card.review_comments} /></>)}
    </DetailShell>
  );
}

function SWMSDetail({ card }: { card: SWMSCard }) {
  return (
    <DetailShell title="SWMS Detail">
      <KVRow label="Work activity" value={card.work_activity} />
      <KVRow label="Review date" value={card.review_date} />
      {card.high_risk_activities?.length > 0 && (<><SubHead title="High-Risk Construction Work" /><BulletList items={card.high_risk_activities} color="var(--ks-warning)" /></>)}
      {card.hazards_identified?.length > 0 && (<><SubHead title="Hazards Identified" /><BulletList items={card.hazards_identified} /></>)}
      {card.control_measures?.length > 0 && (<><SubHead title="Control Measures" /><BulletList items={card.control_measures} /></>)}
      {card.ppe_required?.length > 0 && (<><SubHead title="PPE Required" /><BulletList items={card.ppe_required} color="var(--ks-muted)" /></>)}
      {card.responsible_persons?.length > 0 && (<><SubHead title="Responsible Persons" /><BulletList items={card.responsible_persons} color="var(--ks-muted)" /></>)}
      {card.licence_requirements?.length > 0 && (<><SubHead title="Licence Requirements" /><BulletList items={card.licence_requirements} /></>)}
    </DetailShell>
  );
}

function IncidentDetail({ card }: { card: IncidentReportCard }) {
  return (
    <DetailShell title="Incident Report Detail">
      <KVRow label="Date" value={card.incident_date} />
      <KVRow label="Location" value={card.incident_location} />
      <KVRow label="Type" value={card.incident_type} />
      <KVRow label="Injuries / damage" value={card.injuries_or_damage} />
      {card.event_description && (
        <><SubHead title="Event Description" /><p className="text-sm" style={{ color: "var(--ks-text)" }}>{card.event_description}</p></>
      )}
      {card.immediate_actions?.length > 0 && (<><SubHead title="Immediate Actions" /><BulletList items={card.immediate_actions} /></>)}
      {card.root_causes?.length > 0 && (<><SubHead title="Root Causes" /><BulletList items={card.root_causes} color="var(--ks-warning)" /></>)}
      {card.corrective_actions?.length > 0 && (<><SubHead title="Corrective Actions" /><BulletList items={card.corrective_actions} /></>)}
      {card.persons_involved?.length > 0 && (<><SubHead title="Persons Involved" /><BulletList items={card.persons_involved} color="var(--ks-muted)" /></>)}
      {card.regulatory_notifications?.length > 0 && (<><SubHead title="Regulatory Notifications" /><BulletList items={card.regulatory_notifications} /></>)}
    </DetailShell>
  );
}

function ITPDetail({ card }: { card: ITPCard }) {
  return (
    <DetailShell title="ITP Detail">
      <KVRow label="Activity" value={card.activity} />
      <KVRow label="Project" value={card.project_name} />
      <KVRow label="Inspection authority" value={card.inspection_authority} />
      <KVRow label="Overall status" value={card.overall_status} />
      {card.hold_points?.length > 0 && (<><SubHead title="Hold Points" /><BulletList items={card.hold_points} color="var(--ks-warning)" /></>)}
      {card.witness_points?.length > 0 && (<><SubHead title="Witness Points" /><BulletList items={card.witness_points} /></>)}
      {card.test_results_summary?.length > 0 && (<><SubHead title="Test Results" /><BulletList items={card.test_results_summary} /></>)}
      {card.outstanding_items?.length > 0 && (<><SubHead title="Outstanding Items" /><BulletList items={card.outstanding_items} color="var(--ks-warning)" /></>)}
    </DetailShell>
  );
}

function GeotechnicalDetail({ card }: { card: GeotechnicalReportCard }) {
  return (
    <DetailShell title="Geotechnical Report Detail">
      <KVRow label="Site address" value={card.site_address} />
      <KVRow label="Project" value={card.project_description} />
      <KVRow label="Report no." value={card.report_number} />
      <KVRow label="Issue status" value={card.issue_status} />
      <SubHead title="Investigation Scope" />
      <KVRow label="Fieldwork dates" value={card.fieldwork_dates} />
      <KVRow label="Boreholes drilled" value={card.boreholes_count} />
      <KVRow label="Maximum depth" value={card.max_depth_m != null ? `${card.max_depth_m} m` : null} />
      {card.investigation_methods?.length > 0 && (<><SubHead title="Methods" /><BulletList items={card.investigation_methods} /></>)}
      <SubHead title="Subsurface Conditions" />
      {card.soil_profile_summary && <p className="text-sm" style={{ color: "var(--ks-text)" }}>{card.soil_profile_summary}</p>}
      <KVRow label="Groundwater depth" value={card.groundwater_depth_range} />
      <KVRow label="Design GWL" value={card.design_groundwater_level} />
      {(card.site_classification_as2870 || card.design_soil_movement_mm) && (
        <><SubHead title="Site Classification (AS 2870)" />
          <KVRow label="Classification" value={card.site_classification_as2870} />
          <KVRow label="Design soil movement" value={card.design_soil_movement_mm} /></>
      )}
      {(card.rock_type || card.rqd_range) && (
        <><SubHead title="Rock Characteristics" />
          <KVRow label="Rock type" value={card.rock_type} />
          <KVRow label="RQD range" value={card.rqd_range} />
          <KVRow label="UCS range" value={card.ucs_range_mpa} />
          <KVRow label="RMR" value={card.rock_mass_rating} /></>
      )}
      {(card.recommended_foundation_type || card.founding_level) && (
        <><SubHead title="Foundation Recommendations" />
          <KVRow label="Foundation type" value={card.recommended_foundation_type} />
          <KVRow label="Founding level" value={card.founding_level} />
          <KVRow label="Indicative capacity" value={card.indicative_capacity} /></>
      )}
      {(card.seismic_hazard_factor || card.liquefaction_assessment) && (
        <><SubHead title="Geohazards" />
          <KVRow label="Seismic Z" value={card.seismic_hazard_factor} />
          <KVRow label="Liquefaction" value={card.liquefaction_assessment} /></>
      )}
      {card.key_findings?.length > 0 && (<><SubHead title="Key Findings" /><BulletList items={card.key_findings} /></>)}
      {card.construction_considerations?.length > 0 && (<><SubHead title="Construction Considerations" /><BulletList items={card.construction_considerations} /></>)}
    </DetailShell>
  );
}

// ── Main card ─────────────────────────────────────────────────────────────────

interface Props { card: SummaryCardType }

export function SummaryCard({ card }: Props) {
  return (
    <div className="flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs font-mono uppercase tracking-widest mb-1" style={{ color: "var(--ks-gold)" }}>
            {card.doc_type.replace(/_/g, " ")}
          </p>
          <p className="text-sm" style={{ color: "var(--ks-text)" }}>{card.plain_summary}</p>
        </div>
        <span className="text-xs font-mono px-2 py-1 rounded shrink-0"
          style={{ background: "var(--ks-graphite)", color: "var(--ks-muted)" }}>
          {Math.round(card.confidence * 100)}% conf.
        </span>
      </div>

      {/* Parties */}
      {card.parties.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>Parties</h3>
          {card.parties.map((p, i) => (
            <div key={i} className="text-sm py-1 border-b" style={{ borderColor: "var(--ks-rule)", color: "var(--ks-text)" }}>
              <span style={{ color: "var(--ks-muted)" }}>{p.role}: </span>
              {p.name ?? "—"}
              {p.abn ? <span style={{ color: "var(--ks-faint)" }}> · ABN {p.abn}</span> : null}
            </div>
          ))}
        </section>
      )}

      {/* Dates */}
      {card.dates.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>Dates</h3>
          {card.dates.map((d, i) => (
            <div key={i} className="flex justify-between text-sm py-1 border-b" style={{ borderColor: "var(--ks-rule)" }}>
              <span style={{ color: "var(--ks-muted)" }}>{d.label}</span>
              <span style={{ color: "var(--ks-champagne)" }}>{d.value}</span>
            </div>
          ))}
        </section>
      )}

      {/* Generic monetary amounts (non-specialised types) */}
      {!isProgressClaim(card) && !isContract(card) && !isBOQ(card) && !isCostReport(card) && !isDelayClaim(card) && card.monetary_amounts.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>Amounts</h3>
          {card.monetary_amounts.map((a, i) => <AmountRow key={i} a={a} />)}
        </section>
      )}

      {/* Reference numbers */}
      {card.reference_numbers.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>References</h3>
          {card.reference_numbers.map((r, i) => (
            <div key={i} className="flex justify-between text-sm py-1 border-b" style={{ borderColor: "var(--ks-rule)" }}>
              <span style={{ color: "var(--ks-muted)" }}>{r.label}</span>
              <span style={{ color: "var(--ks-champagne)" }}>{r.value}</span>
            </div>
          ))}
        </section>
      )}

      {/* Tier-2 type-specific detail blocks */}
      {isProgressClaim(card)  && <ProgressClaimDetail card={card} />}
      {isContract(card)       && <ContractDetail card={card as ContractCard} />}
      {isScopeOfWorks(card)   && <ScopeDetail card={card as ScopeOfWorksCard} />}
      {isTender(card)         && <TenderDetail card={card as TenderCard} />}
      {isBOQ(card)            && <BOQDetail card={card as BillOfQuantitiesCard} />}
      {isCostReport(card)     && <CostReportDetail card={card as CostReportCard} />}
      {isDelayClaim(card)     && <DelayClaimDetail card={card as DelayClaimCard} />}
      {isProgressReport(card) && <ProgressReportDetail card={card as ProgressReportCard} />}
      {isSiteDiary(card)      && <SiteDiaryDetail card={card as SiteDiaryCard} />}
      {isMeetingMinutes(card) && <MeetingMinutesDetail card={card as MeetingMinutesCard} />}
      {isRFI(card)            && <RFIDetail card={card as RFICard} />}
      {isSubmittal(card)      && <SubmittalDetail card={card as SubmittalCard} />}
      {isSWMS(card)           && <SWMSDetail card={card as SWMSCard} />}
      {isIncidentReport(card) && <IncidentDetail card={card as IncidentReportCard} />}
      {isITP(card)            && <ITPDetail card={card as ITPCard} />}
      {isGeotechnical(card)   && <GeotechnicalDetail card={card as GeotechnicalReportCard} />}

      {/* Flags */}
      <FlagsPanel flags={card.notable_observations} />

      {/* Disclaimer */}
      <p className="text-xs italic pt-2 border-t" style={{ color: "var(--ks-faint)", borderColor: "var(--ks-rule)" }}>
        {card.disclaimer}
      </p>
    </div>
  );
}
