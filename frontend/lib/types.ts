export type DocType =
  | "progress_claim"
  | "payment_schedule"
  | "tax_invoice"
  | "rcti"
  | "subcontract"
  | "variation"
  | "eot"
  | "statutory_declaration"
  | "compliance_certificate"
  | "unknown";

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

export type SummaryCard = ProgressClaimCard | Tier1Card;

export interface ProcessedDocument {
  id: string;
  filename: string;
  processed_at: string;
  card: SummaryCard;
}

export function isProgressClaim(card: SummaryCard): card is ProgressClaimCard {
  return card.doc_type === "progress_claim";
}
