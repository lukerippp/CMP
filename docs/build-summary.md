# Build Summary — QLD Construction Document Summariser

## What was built

A full-stack MVP consisting of:

- **FastAPI backend** (`backend/`) — accepts PDF uploads, extracts text, classifies and summarises via a pluggable LLM provider, stores results in SQLite, and exposes two API endpoints.
- **Next.js frontend** (`frontend/`) — a two-pane review workspace: source PDF on the left, structured summary card + "flags for your review" panel on the right, with a persistent disclaimer footer.
- **Synthetic test samples** (`samples/`) — three realistic but entirely fictional QLD construction documents (progress claim, tax invoice, subcontract) used by the test suite.

## Key decisions

| Decision | Rationale |
|----------|-----------|
| PyMuPDF primary, pdfplumber fallback | PROJECT.md extraction-first rule; pdfplumber handles table-heavy PDFs |
| `import pymupdf` not `import fitz` | PyMuPDF deprecated the `fitz` alias in recent versions |
| `LLMProvider` ABC with `GeminiProvider` + `OllamaProvider` | PROJECT.md mandates provider abstraction; `LLM_PROVIDER` env var selects at runtime |
| `response_schema` on all Gemini calls | PROJECT.md: never parse free-form text with regex |
| `DISCLAIMER` constant in `schemas.py` | Single source of truth; every card carries it automatically via Pydantic default |
| `MockProvider` in `conftest.py` | Tests are deterministic and free; no LLM API calls during CI |
| Accountability firewall in provider system prompts | Enforced at the LLM layer, not just in UI copy |
| Graceful degradation returning `UNKNOWN` Tier-1 card | PROJECT.md: pipeline must never hard-fail on unexpected input |
| SQLite via SQLAlchemy | Zero infrastructure for MVP; straightforward to swap later |
| Neo Kinpaku tokens in `globals.css` as CSS custom properties | Keeps DESIGN.md tokens accessible to inline styles across all components without a separate theme provider |

## How to run

### Backend

```bash
cd backend
cp .env.example .env           # fill GEMINI_API_KEY if using Gemini
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000**.

### Generate / regenerate synthetic samples

```bash
python samples/gen_samples.py
```

### Run tests

```bash
python -m pytest tests/ -v
```

### Switch LLM provider

```bash
# Use Gemini Flash-Lite (production)
LLM_PROVIDER=gemini GEMINI_API_KEY=xxx uvicorn backend.main:app --port 8000

# Use Ollama locally (zero cost, iterate on prompts)
LLM_PROVIDER=ollama OLLAMA_MODEL=llama3.2 uvicorn backend.main:app --port 8000
```

## Accountability firewall — verification checklist

Run through these manually after starting both servers:

- [ ] Upload `samples/synthetic_progress_claim.pdf` → Tier-2 card shows claim detail block with claim period, amounts, retention
- [ ] Upload `samples/synthetic_tax_invoice.pdf` → Tier-1 card labelled "tax invoice"
- [ ] Upload `samples/synthetic_subcontract.pdf` → Tier-1 card labelled "subcontract"
- [ ] Disclaimer appears in the card AND in the footer on every result
- [ ] No card output contains the words: "valid", "compliant", "you owe", "approve", "reject", "due by"
- [ ] Non-PDF file upload returns an error message, not a crash

## Residual risks / next steps

| Risk | Notes |
|------|-------|
| Gemini model name | `gemini-2.0-flash-lite` — check for deprecation notices and update `GEMINI_MODEL` env if needed |
| Long documents (>8k tokens) | Full subcontracts will be silently truncated at the provider level; chunked summarisation not yet implemented |
| Scanned PDFs | Text extraction returns near-empty string; pdfplumber fallback also fails; vision path not implemented — results in a degraded Tier-1 card |
| No upload authentication | The `/api/upload` endpoint is unauthenticated; add auth before any public deployment |
| Ollama JSON reliability | Small models occasionally return malformed JSON; `OllamaProvider` catches parse errors and returns a default, but quality degrades silently |
