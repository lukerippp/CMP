"use client";
import { useState, useCallback } from "react";
import { UploadZone } from "@/components/upload-zone";
import { DocumentViewer } from "@/components/document-viewer";
import { SummaryCard } from "@/components/summary-card";
import { uploadDocument } from "@/lib/api";
import { ProcessedDocument } from "@/lib/types";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ProcessedDocument | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFile = useCallback(async (f: File) => {
    setFile(f);
    setResult(null);
    setError(null);
    setLoading(true);
    try {
      const doc = await uploadDocument(f);
      setResult(doc);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <div className="flex flex-col flex-1">
      {/* Top bar */}
      <header
        className="px-6 py-4 flex items-center gap-4 border-b shrink-0"
        style={{
          background: "var(--ks-lacquer-deep)",
          borderColor: "var(--ks-rule)",
        }}
      >
        <h1
          className="text-sm font-mono uppercase tracking-widest"
          style={{ color: "var(--ks-gold)" }}
        >
          Construction Document Summariser
        </h1>
        <span className="text-xs" style={{ color: "var(--ks-muted)" }}>
          Queensland · Summariser only
        </span>
      </header>

      {/* Two-pane workspace */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left pane — upload + source document */}
        <div
          className="flex flex-col w-1/2 p-5 gap-4 overflow-auto border-r"
          style={{
            background: "var(--ks-lacquer)",
            borderColor: "var(--ks-rule)",
          }}
        >
          <UploadZone onFile={handleFile} loading={loading} />
          <div className="flex-1 min-h-0" style={{ minHeight: "300px" }}>
            <DocumentViewer file={file} />
          </div>
        </div>

        {/* Right pane — summary card */}
        <div
          className="w-1/2 overflow-auto p-5"
          style={{ background: "var(--ks-lacquer)" }}
        >
          {error && (
            <p
              className="text-sm rounded p-3 mb-4"
              style={{
                background: "var(--ks-graphite)",
                color: "var(--ks-warning)",
                border: "1px solid var(--ks-warning)",
              }}
            >
              {error}
            </p>
          )}

          {loading && (
            <p className="text-sm" style={{ color: "var(--ks-muted)" }}>
              Analysing document…
            </p>
          )}

          {result && !loading && <SummaryCard card={result.card} />}

          {!result && !loading && !error && (
            <p className="text-sm" style={{ color: "var(--ks-faint)" }}>
              Upload a PDF to see the summary card here.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
