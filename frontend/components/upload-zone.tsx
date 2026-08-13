"use client";
import { useCallback, useState } from "react";
import { Upload } from "lucide-react";

interface Props {
  onFile: (file: File) => void;
  loading: boolean;
}

export function UploadZone({ onFile, loading }: Props) {
  const [dragging, setDragging] = useState(false);

  const handle = useCallback(
    (file: File) => {
      if (file.type === "application/pdf") onFile(file);
    },
    [onFile]
  );

  return (
    <label
      className="flex flex-col items-center justify-center gap-3 h-48 rounded cursor-pointer transition-colors select-none"
      style={{
        border: `1px dashed ${
          dragging ? "var(--ks-gold)" : "var(--ks-rule-strong)"
        }`,
        background: dragging
          ? "oklch(84% 0.19 80.46 / 0.06)"
          : "var(--ks-raised)",
        opacity: loading ? 0.6 : 1,
        pointerEvents: loading ? "none" : "auto",
      }}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        const file = e.dataTransfer.files[0];
        if (file) handle(file);
      }}
    >
      <Upload size={28} style={{ color: "var(--ks-gold)" }} />
      <span
        style={{ color: "var(--ks-text)" }}
        className="text-sm font-medium"
      >
        {loading ? "Processing…" : "Drop a PDF here or click to select"}
      </span>
      <span style={{ color: "var(--ks-muted)" }} className="text-xs">
        Queensland construction documents only
      </span>
      <input
        type="file"
        accept="application/pdf"
        className="hidden"
        disabled={loading}
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) handle(f);
          e.target.value = "";
        }}
      />
    </label>
  );
}
