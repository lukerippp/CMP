import { SummaryCard as SummaryCardType, isProgressClaim, MonetaryAmount } from "@/lib/types";
import { FlagsPanel } from "./flags-panel";

function AmountRow({ a }: { a: MonetaryAmount }) {
  return (
    <div
      className="flex justify-between py-1 text-sm border-b"
      style={{ borderColor: "var(--ks-rule)" }}
    >
      <span style={{ color: "var(--ks-muted)" }}>{a.label}</span>
      <span style={{ color: "var(--ks-champagne)" }}>
        {a.amount != null
          ? `$${a.amount.toLocaleString("en-AU", { minimumFractionDigits: 2 })}`
          : "—"}
      </span>
    </div>
  );
}

interface Props {
  card: SummaryCardType;
}

export function SummaryCard({ card }: Props) {
  const isPc = isProgressClaim(card);

  return (
    <div className="flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <p
            className="text-xs font-mono uppercase tracking-widest mb-1"
            style={{ color: "var(--ks-gold)" }}
          >
            {card.doc_type.replace(/_/g, " ")}
          </p>
          <p className="text-sm" style={{ color: "var(--ks-text)" }}>
            {card.plain_summary}
          </p>
        </div>
        <span
          className="text-xs font-mono px-2 py-1 rounded shrink-0"
          style={{
            background: "var(--ks-graphite)",
            color: "var(--ks-muted)",
          }}
        >
          {Math.round(card.confidence * 100)}% conf.
        </span>
      </div>

      {/* Parties */}
      {card.parties.length > 0 && (
        <section>
          <h3
            className="text-xs font-mono uppercase tracking-widest mb-2"
            style={{ color: "var(--ks-muted)" }}
          >
            Parties
          </h3>
          {card.parties.map((p, i) => (
            <div
              key={i}
              className="text-sm py-1 border-b"
              style={{ borderColor: "var(--ks-rule)", color: "var(--ks-text)" }}
            >
              <span style={{ color: "var(--ks-muted)" }}>{p.role}: </span>
              {p.name ?? "—"}
              {p.abn ? (
                <span style={{ color: "var(--ks-faint)" }}> · ABN {p.abn}</span>
              ) : null}
            </div>
          ))}
        </section>
      )}

      {/* Dates */}
      {card.dates.length > 0 && (
        <section>
          <h3
            className="text-xs font-mono uppercase tracking-widest mb-2"
            style={{ color: "var(--ks-muted)" }}
          >
            Dates
          </h3>
          {card.dates.map((d, i) => (
            <div
              key={i}
              className="flex justify-between text-sm py-1 border-b"
              style={{ borderColor: "var(--ks-rule)" }}
            >
              <span style={{ color: "var(--ks-muted)" }}>{d.label}</span>
              <span style={{ color: "var(--ks-champagne)" }}>{d.value}</span>
            </div>
          ))}
        </section>
      )}

      {/* Monetary amounts (Tier-1 generic list) */}
      {!isPc && card.monetary_amounts.length > 0 && (
        <section>
          <h3
            className="text-xs font-mono uppercase tracking-widest mb-2"
            style={{ color: "var(--ks-muted)" }}
          >
            Amounts
          </h3>
          {card.monetary_amounts.map((a, i) => (
            <AmountRow key={i} a={a} />
          ))}
        </section>
      )}

      {/* Reference numbers */}
      {card.reference_numbers.length > 0 && (
        <section>
          <h3
            className="text-xs font-mono uppercase tracking-widest mb-2"
            style={{ color: "var(--ks-muted)" }}
          >
            References
          </h3>
          {card.reference_numbers.map((r, i) => (
            <div
              key={i}
              className="flex justify-between text-sm py-1 border-b"
              style={{ borderColor: "var(--ks-rule)" }}
            >
              <span style={{ color: "var(--ks-muted)" }}>{r.label}</span>
              <span style={{ color: "var(--ks-champagne)" }}>{r.value}</span>
            </div>
          ))}
        </section>
      )}

      {/* Tier-2: Progress Claim detail block */}
      {isPc && (
        <section
          className="rounded p-3"
          style={{
            background: "var(--ks-graphite)",
            border: "1px solid var(--ks-rule-strong)",
          }}
        >
          <h3
            className="text-xs font-mono uppercase tracking-widest mb-3"
            style={{ color: "var(--ks-gold)" }}
          >
            Progress Claim Detail
          </h3>

          {card.claim_period && (
            <p className="text-sm mb-3" style={{ color: "var(--ks-muted)" }}>
              Period:{" "}
              <span style={{ color: "var(--ks-text)" }}>{card.claim_period}</span>
            </p>
          )}

          {card.work_completed_to_date && (
            <AmountRow a={card.work_completed_to_date} />
          )}
          {card.previously_claimed && (
            <AmountRow a={card.previously_claimed} />
          )}
          {card.this_claim && <AmountRow a={card.this_claim} />}
          {card.retention_amount && <AmountRow a={card.retention_amount} />}
          {card.retention_percent && (
            <div
              className="flex justify-between py-1 text-sm border-b"
              style={{ borderColor: "var(--ks-rule)" }}
            >
              <span style={{ color: "var(--ks-muted)" }}>Retention rate</span>
              <span style={{ color: "var(--ks-champagne)" }}>
                {card.retention_percent}
              </span>
            </div>
          )}
          {card.gst_amount && <AmountRow a={card.gst_amount} />}
          {card.total_with_gst && (
            <div
              className="flex justify-between py-2 text-sm font-semibold mt-1"
              style={{
                color: "var(--ks-champagne)",
                borderTop: "1px solid var(--ks-rule-strong)",
              }}
            >
              <span>{card.total_with_gst.label}</span>
              <span>
                {card.total_with_gst.amount != null
                  ? `$${card.total_with_gst.amount.toLocaleString("en-AU", {
                      minimumFractionDigits: 2,
                    })}`
                  : "—"}
              </span>
            </div>
          )}

          {(card.contract_reference || card.qbcc_form_number) && (
            <div className="mt-2 flex flex-col gap-1">
              {card.contract_reference && (
                <p className="text-xs" style={{ color: "var(--ks-muted)" }}>
                  Contract ref: {card.contract_reference}
                </p>
              )}
              {card.qbcc_form_number && (
                <p className="text-xs" style={{ color: "var(--ks-muted)" }}>
                  QBCC Form: {card.qbcc_form_number}
                </p>
              )}
            </div>
          )}
        </section>
      )}

      {/* Flags */}
      <FlagsPanel flags={card.notable_observations} />

      {/* Disclaimer */}
      <p
        className="text-xs italic pt-2 border-t"
        style={{
          color: "var(--ks-faint)",
          borderColor: "var(--ks-rule)",
        }}
      >
        {card.disclaimer}
      </p>
    </div>
  );
}
