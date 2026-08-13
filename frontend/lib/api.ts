import { ProcessedDocument } from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function uploadDocument(file: File): Promise<ProcessedDocument> {
  const form = new FormData();
  form.append("file", file);
  const resp = await fetch(`${API_BASE}/api/upload`, {
    method: "POST",
    body: form,
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: resp.statusText }));
    throw new Error(err.detail ?? "Upload failed");
  }
  return resp.json();
}

export async function getDocument(id: string): Promise<ProcessedDocument> {
  const resp = await fetch(`${API_BASE}/api/documents/${id}`);
  if (!resp.ok) throw new Error("Document not found");
  return resp.json();
}
