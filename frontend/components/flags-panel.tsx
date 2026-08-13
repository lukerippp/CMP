import { Flag } from "@/lib/types";
import { AlertCircle, Info } from "lucide-react";

interface Props {
  flags: Flag[];
}

export function FlagsPanel({ flags }: Props) {
  if (!flags.length) return null;
  return (
    <section>
      <h3
        className="text-xs font-mono uppercase tracking-widest mb-3"
        style={{ color: "var(--ks-muted)" }}
      >
        Flags for your review
      </h3>
      <ul className="flex flex-col gap-2">
        {flags.map((f, i) => (
          <li
            key={i}
            className="flex gap-3 rounded p-3 text-sm"
            style={{
              background: "var(--ks-graphite)",
              border: `1px solid ${
                f.severity === "review"
                  ? "var(--ks-warning)"
                  : "var(--ks-rule)"
              }`,
              color: "var(--ks-text)",
            }}
          >
            {f.severity === "review" ? (
              <AlertCircle
                size={16}
                style={{ color: "var(--ks-warning)", flexShrink: 0, marginTop: 2 }}
              />
            ) : (
              <Info
                size={16}
                style={{ color: "var(--ks-gold)", flexShrink: 0, marginTop: 2 }}
              />
            )}
            <div>
              <p>{f.observation}</p>
              <p
                className="text-xs mt-1"
                style={{ color: "var(--ks-faint)" }}
              >
                Source: {f.source_text}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
