# QLD Construction Document Summariser — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a running full-stack MVP that accepts a QLD construction PDF upload and returns a structured plain-language summary card plus a "flags for your review" panel in a two-pane UI.

**Architecture:** FastAPI backend with PyMuPDF text extraction → LLMProvider abstraction (Gemini Flash-Lite primary, Ollama fallback) → Pydantic-validated card → Next.js two-pane frontend. SQLite stores processed documents. Extraction-first: text layer always extracted before any LLM call; vision path only on scanned/empty text.

**Tech Stack:** Python 3.13 / FastAPI / PyMuPDF / pdfplumber / Pydantic v2 / SQLAlchemy / SQLite / google-genai SDK / requests (Ollama) | Next.js 15 (App Router) / TypeScript / Tailwind CSS / shadcn/ui / lucide-react

**Spec:** `PROJECT.md`, `DESIGN.md`, `CLAUDE.MD` (all at project root)

## Global Constraints

- Australian English throughout (summarise, organise, licence)
- Queensland jurisdiction only — QBCC/BIF Act regime
- Accountability firewall: every output phrases observations about the document, never determinations. No validity verdicts, no "you owe $X", no statutory deadline computation, no approve/reject
- Disclaimer on every card: `"This is a summary tool, not advice. Verify all figures and details against the original document."`
- Text extraction before LLM; vision fallback only on scanned docs
- All model calls use enforced structured output (JSON schema / response_schema) — no regex parsing of free-form text
- LLM_PROVIDER env var selects provider: `gemini` or `ollama`
- No API keys in code; all config via `.env`
- Test on synthetic documents only — never real client PDFs
- Python 3.11+ (we have 3.13); Node 22 / npm 10

---

## File Map

```
backend/
  main.py                      # FastAPI app, CORS, router mount, /health
  config.py                    # get_provider() reads LLM_PROVIDER env var
  requirements.txt
  .env.example
  api/
    __init__.py
    routes.py                  # POST /api/upload, GET /api/documents/{id}
  models/
    __init__.py
    schemas.py                 # All Pydantic schemas — the locked data contract
  extraction/
    __init__.py
    pdf.py                     # extract_text(path) -> str; pdfplumber fallback
  llm/
    __init__.py
    base.py                    # LLMProvider ABC: classify(), summarise_tier1(), summarise_progress_claim()
    ollama.py                  # OllamaProvider — local zero-cost dev
    gemini.py                  # GeminiProvider — primary production
  pipeline/
    __init__.py
    classify.py                # classify_document(text, provider) -> DocClassification
    summarise.py               # summarise_document(text, classification, provider) -> card
  db/
    __init__.py
    database.py                # SQLAlchemy engine, SessionLocal, Base, get_db()
    models.py                  # Document ORM model

frontend/
  package.json
  tsconfig.json
  tailwind.config.ts
  next.config.ts
  components.json              # shadcn/ui config
  app/
    layout.tsx                 # root layout, disclaimer footer
    page.tsx                   # two-pane workspace — orchestrates state
    globals.css                # CSS custom properties for Neo Kinpaku tokens
  components/
    upload-zone.tsx            # drag/drop + file-input PDF upload
    document-viewer.tsx        # left pane: PDF iframe embed
    summary-card.tsx           # right pane: Tier-1 + Tier-2 fields
    flags-panel.tsx            # "Flags for your review" observation list
    disclaimer-footer.tsx      # persistent disclaimer bar
  lib/
    api.ts                     # uploadDocument(file) -> ProcessedDocument
    types.ts                   # TypeScript types mirroring Pydantic schemas

samples/
  gen_samples.py               # generates synthetic PDFs via reportlab
  synthetic_progress_claim.pdf
  synthetic_tax_invoice.pdf
  synthetic_subcontract.pdf

tests/
  conftest.py                  # fixtures: sample PDF paths, MockProvider
  test_extraction.py
  test_classification.py
  test_pipeline.py
  test_e2e.py                  # httpx TestClient end-to-end

docs/
  build-summary.md
  superpowers/plans/
    2026-08-13-qld-construction-summariser.md  (this file)
```

---

## Task 1: Backend Scaffold

**Files:**
- Create: `backend/main.py`
- Create: `backend/config.py`
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `backend/api/__init__.py`, `backend/models/__init__.py`, `backend/extraction/__init__.py`, `backend/llm/__init__.py`, `backend/pipeline/__init__.py`, `backend/db/__init__.py`

**Interfaces:**
- Produces: `backend/` importable package; `uvicorn backend.main:app` starts successfully

- [ ] **Step 1: Create requirements.txt**

```
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
pymupdf>=1.24.0
pdfplumber>=0.11.0
pydantic>=2.7.0
sqlalchemy>=2.0.0
python-multipart>=0.0.9
httpx>=0.27.0
requests>=2.32.0
google-genai>=1.0.0
python-dotenv>=1.0.0
pytest>=8.0.0
pytest-asyncio>=0.23.0
reportlab>=4.2.0
```

- [ ] **Step 2: Create .env.example**

```
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
OLLAMA_URL=http://localhost:11434
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.0-flash-lite
```

- [ ] **Step 3: Create config.py**

```python
import os
from dotenv import load_dotenv

load_dotenv()

def get_provider():
    from backend.llm.base import LLMProvider
    name = os.environ.get("LLM_PROVIDER", "ollama").lower()
    if name == "gemini":
        from backend.llm.gemini import GeminiProvider
        return GeminiProvider()
    from backend.llm.ollama import OllamaProvider
    return OllamaProvider(
        model=os.environ.get("OLLAMA_MODEL", "llama3.2"),
        base_url=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
    )
```

- [ ] **Step 4: Create main.py skeleton**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="QLD Construction Document Summariser")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}
```

- [ ] **Step 5: Create all __init__.py files** (empty files for package structure)

- [ ] **Step 6: Install dependencies**

```bash
cd backend && pip install -r requirements.txt
```

- [ ] **Step 7: Smoke-test**

```bash
cd backend && uvicorn backend.main:app --reload --port 8000
# visit http://localhost:8000/health — should return {"status": "ok"}
```

---

## Task 2: Data Contract — Pydantic Schemas + TypeScript Types

**Files:**
- Create: `backend/models/schemas.py`
- Create: `frontend/lib/types.ts`

**Interfaces:**
- Produces: All types imported by pipeline, routes, and frontend lib

- [ ] **Step 1: Write backend/models/schemas.py**

```python
from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field

DISCLAIMER = "This is a summary tool, not advice. Verify all figures and details against the original document."

class DocType(str, Enum):
    PROGRESS_CLAIM = "progress_claim"
    PAYMENT_SCHEDULE = "payment_schedule"
    TAX_INVOICE = "tax_invoice"
    RCTI = "rcti"
    SUBCONTRACT = "subcontract"
    VARIATION = "variation"
    EOT = "eot"
    STATUTORY_DECLARATION = "statutory_declaration"
    COMPLIANCE_CERTIFICATE = "compliance_certificate"
    UNKNOWN = "unknown"

class Party(BaseModel):
    role: str
    name: str | None = None
    abn: str | None = None

class DateRef(BaseModel):
    label: str
    value: str
    source_text: str

class MonetaryAmount(BaseModel):
    label: str
    amount: float | None = None
    currency: str = "AUD"
    source_text: str

class Flag(BaseModel):
    observation: str
    source_text: str
    severity: Literal["info", "review"] = "info"

class RefNumber(BaseModel):
    label: str
    value: str

class DocClassification(BaseModel):
    doc_type: DocType
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str

class Tier1Card(BaseModel):
    doc_type: DocType = DocType.UNKNOWN
    confidence: float = 0.0
    parties: list[Party] = []
    dates: list[DateRef] = []
    monetary_amounts: list[MonetaryAmount] = []
    reference_numbers: list[RefNumber] = []
    plain_summary: str = ""
    notable_observations: list[Flag] = []
    disclaimer: str = DISCLAIMER

class ProgressClaimCard(Tier1Card):
    doc_type: DocType = DocType.PROGRESS_CLAIM
    claim_period: str | None = None
    work_completed_to_date: MonetaryAmount | None = None
    previously_claimed: MonetaryAmount | None = None
    this_claim: MonetaryAmount | None = None
    retention_amount: MonetaryAmount | None = None
    retention_percent: str | None = None
    gst_amount: MonetaryAmount | None = None
    total_with_gst: MonetaryAmount | None = None
    contract_reference: str | None = None
    qbcc_form_number: str | None = None

class ProcessedDocument(BaseModel):
    id: str
    filename: str
    processed_at: str
    card: ProgressClaimCard | Tier1Card = Field(discriminator=None)
```

- [ ] **Step 2: Write frontend/lib/types.ts**

```typescript
export type DocType =
  | "progress_claim" | "payment_schedule" | "tax_invoice" | "rcti"
  | "subcontract" | "variation" | "eot" | "statutory_declaration"
  | "compliance_certificate" | "unknown";

export interface Party { role: string; name?: string; abn?: string; }
export interface DateRef { label: string; value: string; source_text: string; }
export interface MonetaryAmount { label: string; amount?: number; currency: string; source_text: string; }
export interface Flag { observation: string; source_text: string; severity: "info" | "review"; }
export interface RefNumber { label: string; value: string; }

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
```

- [ ] **Step 3: Verify Pydantic model round-trips (manual check)**

```python
# python -c "..."
from backend.models.schemas import ProgressClaimCard, Tier1Card, DocType
t1 = Tier1Card(plain_summary="The document states something.")
assert t1.disclaimer == "This is a summary tool, not advice. Verify all figures and details against the original document."
pc = ProgressClaimCard(plain_summary="The document states a claim of $50,000.", claim_period="May 2026")
assert pc.doc_type == DocType.PROGRESS_CLAIM
print("Schema smoke-test passed")
```

```bash
cd backend && python -c "
from backend.models.schemas import ProgressClaimCard, Tier1Card, DocType
t1 = Tier1Card(plain_summary='The document states something.')
assert t1.disclaimer == 'This is a summary tool, not advice. Verify all figures and details against the original document.'
pc = ProgressClaimCard(plain_summary='The document states a claim.', claim_period='May 2026')
assert pc.doc_type == DocType.PROGRESS_CLAIM
print('Schema smoke-test passed')
"
```

---

## Task 3: PDF Text Extraction

**Files:**
- Create: `backend/extraction/pdf.py`
- Create: `tests/test_extraction.py`

**Interfaces:**
- Consumes: nothing (stdlib + fitz + pdfplumber)
- Produces: `extract_text(pdf_path: Path) -> str`

- [ ] **Step 1: Write the failing test first**

```python
# tests/test_extraction.py
from pathlib import Path
import pytest
from backend.extraction.pdf import extract_text

SAMPLES = Path(__file__).parent.parent / "samples"

def test_extract_text_returns_string(tmp_path):
    # Create a minimal valid PDF with reportlab
    from reportlab.pdfgen import canvas
    pdf_path = tmp_path / "test.pdf"
    c = canvas.Canvas(str(pdf_path))
    c.drawString(100, 750, "PROGRESS CLAIM No. 5")
    c.drawString(100, 730, "Claimed Amount: $50,000.00")
    c.save()
    text = extract_text(pdf_path)
    assert isinstance(text, str)
    assert len(text) > 10

def test_extract_text_finds_keywords(tmp_path):
    from reportlab.pdfgen import canvas
    pdf_path = tmp_path / "claim.pdf"
    c = canvas.Canvas(str(pdf_path))
    c.drawString(100, 750, "PROGRESS CLAIM")
    c.drawString(100, 730, "Contract No: ABC-2024-001")
    c.save()
    text = extract_text(pdf_path)
    assert "PROGRESS CLAIM" in text or "progress claim" in text.lower()
```

- [ ] **Step 2: Run test to confirm it fails**

```bash
cd backend && python -m pytest ../tests/test_extraction.py -v
# Expected: ImportError or ModuleNotFoundError — extract_text not defined yet
```

- [ ] **Step 3: Implement backend/extraction/pdf.py**

```python
from pathlib import Path
import fitz  # PyMuPDF

def extract_text(pdf_path: Path) -> str:
    doc = fitz.open(str(pdf_path))
    pages: list[str] = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()
    full_text = "\n\n".join(pages).strip()
    if len(full_text) < 50:
        return _pdfplumber_fallback(pdf_path)
    return full_text

def _pdfplumber_fallback(pdf_path: Path) -> str:
    import pdfplumber
    with pdfplumber.open(str(pdf_path)) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n\n".join(pages).strip()
```

- [ ] **Step 4: Run tests and confirm pass**

```bash
cd backend && python -m pytest ../tests/test_extraction.py -v
# Expected: PASSED
```

---

## Task 4: LLM Provider Abstraction + OllamaProvider

**Files:**
- Create: `backend/llm/base.py`
- Create: `backend/llm/ollama.py`
- Create: `tests/conftest.py` (mock provider fixture)

**Interfaces:**
- Produces: `LLMProvider` ABC; `OllamaProvider(model, base_url)` concrete impl

- [ ] **Step 1: Write backend/llm/base.py**

```python
from abc import ABC, abstractmethod
from backend.models.schemas import DocClassification, Tier1Card, ProgressClaimCard

class LLMProvider(ABC):
    @abstractmethod
    def classify(self, text: str) -> DocClassification: ...

    @abstractmethod
    def summarise_tier1(self, text: str) -> Tier1Card: ...

    @abstractmethod
    def summarise_progress_claim(self, text: str) -> ProgressClaimCard: ...
```

- [ ] **Step 2: Write tests/conftest.py with MockProvider**

```python
# tests/conftest.py
import pytest
from pathlib import Path
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard,
    MonetaryAmount, Party, Flag, DISCLAIMER,
)

class MockProvider(LLMProvider):
    def classify(self, text: str) -> DocClassification:
        if "progress claim" in text.lower() or "PROGRESS CLAIM" in text:
            return DocClassification(doc_type=DocType.PROGRESS_CLAIM, confidence=0.95, reasoning="Found 'PROGRESS CLAIM' in text.")
        if "tax invoice" in text.lower():
            return DocClassification(doc_type=DocType.TAX_INVOICE, confidence=0.90, reasoning="Found 'tax invoice'.")
        return DocClassification(doc_type=DocType.UNKNOWN, confidence=0.3, reasoning="No clear indicators.")

    def summarise_tier1(self, text: str) -> Tier1Card:
        return Tier1Card(
            doc_type=DocType.UNKNOWN,
            confidence=0.5,
            plain_summary="The document states general construction information.",
            disclaimer=DISCLAIMER,
        )

    def summarise_progress_claim(self, text: str) -> ProgressClaimCard:
        return ProgressClaimCard(
            plain_summary="The document states a progress claim.",
            parties=[Party(role="subcontractor", name="Test Pty Ltd", abn="12 345 678 901")],
            monetary_amounts=[MonetaryAmount(label="This Claim", amount=50000.0, currency="AUD", source_text="$50,000.00")],
            this_claim=MonetaryAmount(label="This Claim", amount=50000.0, currency="AUD", source_text="$50,000.00"),
            claim_period="May 2026",
            disclaimer=DISCLAIMER,
        )

@pytest.fixture
def mock_provider():
    return MockProvider()

SAMPLES = Path(__file__).parent.parent / "samples"

@pytest.fixture
def sample_progress_claim_pdf():
    return SAMPLES / "synthetic_progress_claim.pdf"

@pytest.fixture
def sample_tax_invoice_pdf():
    return SAMPLES / "synthetic_tax_invoice.pdf"

@pytest.fixture
def sample_subcontract_pdf():
    return SAMPLES / "synthetic_subcontract.pdf"
```

- [ ] **Step 3: Write backend/llm/ollama.py**

```python
import json
import os
import requests
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard, DISCLAIMER
)

CLASSIFY_SYSTEM = (
    "You are a document classifier for Queensland construction documents. "
    "Return JSON with fields: doc_type (one of: progress_claim, payment_schedule, "
    "tax_invoice, rcti, subcontract, variation, eot, statutory_declaration, "
    "compliance_certificate, unknown), confidence (0.0 to 1.0), reasoning (string). "
    "Return only valid JSON, no prose."
)

TIER1_SYSTEM = (
    "Extract a structured summary from this Queensland construction document. "
    "Return JSON with: parties (list of {role, name, abn}), "
    "dates (list of {label, value, source_text}), "
    "monetary_amounts (list of {label, amount, currency, source_text}), "
    "reference_numbers (list of {label, value}), "
    "plain_summary (string — begin with 'The document states' or 'The document is'), "
    "notable_observations (list of {observation, source_text, severity}). "
    "NEVER assert validity, compliance, or legal consequence. "
    "Surface only what the document explicitly states. Return only valid JSON."
)

PROGRESS_CLAIM_SYSTEM = (
    TIER1_SYSTEM + " Additionally extract: "
    "claim_period (string), work_completed_to_date ({label, amount, currency, source_text}), "
    "previously_claimed, this_claim, retention_amount, retention_percent (string), "
    "gst_amount, total_with_gst, contract_reference (string), qbcc_form_number (string). "
    "Use null for any field not present in the document."
)

class OllamaProvider(LLMProvider):
    def __init__(self, model: str = "llama3.2", base_url: str = "http://localhost:11434"):
        self.model = model
        self.api_url = f"{base_url}/api/generate"

    def _call(self, prompt: str, system: str) -> dict:
        resp = requests.post(
            self.api_url,
            json={"model": self.model, "prompt": prompt, "system": system, "stream": False, "format": "json"},
            timeout=120,
        )
        resp.raise_for_status()
        return json.loads(resp.json()["response"])

    def classify(self, text: str) -> DocClassification:
        data = self._call(text[:4000], CLASSIFY_SYSTEM)
        try:
            return DocClassification(**data)
        except Exception:
            return DocClassification(doc_type=DocType.UNKNOWN, confidence=0.0, reasoning="Parse error")

    def summarise_tier1(self, text: str) -> Tier1Card:
        data = self._call(text[:6000], TIER1_SYSTEM)
        data.setdefault("plain_summary", "The document contains construction information.")
        data.setdefault("disclaimer", DISCLAIMER)
        return Tier1Card(**{k: v for k, v in data.items() if k in Tier1Card.model_fields})

    def summarise_progress_claim(self, text: str) -> ProgressClaimCard:
        data = self._call(text[:6000], PROGRESS_CLAIM_SYSTEM)
        data.setdefault("plain_summary", "The document states a progress claim.")
        data.setdefault("disclaimer", DISCLAIMER)
        return ProgressClaimCard(**{k: v for k, v in data.items() if k in ProgressClaimCard.model_fields})
```

- [ ] **Step 4: Verify import works**

```bash
cd backend && python -c "from backend.llm.ollama import OllamaProvider; print('OllamaProvider imports OK')"
```

---

## Task 5: GeminiProvider

**Files:**
- Create: `backend/llm/gemini.py`

**Interfaces:**
- Consumes: `LLMProvider` ABC, `schemas.py` models
- Produces: `GeminiProvider` — same interface as OllamaProvider

- [ ] **Step 1: Write backend/llm/gemini.py**

```python
import os
from google import genai
from google.genai import types as gtypes
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, Tier1Card, ProgressClaimCard, DISCLAIMER
)

CLASSIFY_INSTRUCTION = (
    "Classify this Queensland construction document. "
    "Return doc_type (from the enum), confidence (0.0-1.0), and reasoning. "
    "Never assert legal validity or consequences."
)

TIER1_INSTRUCTION = (
    "Extract a structured Tier-1 summary. "
    "phrase plain_summary beginning with 'The document states' or 'The document is'. "
    "notable_observations must be phrased as document observations, never as instructions. "
    "Never assert validity, compliance, or legal consequence. Surface only what the document states."
)

PROGRESS_CLAIM_INSTRUCTION = (
    TIER1_INSTRUCTION + " Also fill all progress-claim-specific fields. "
    "Use null for absent fields."
)

class GeminiProvider(LLMProvider):
    def __init__(self):
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        self.model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-lite")

    def _config(self, schema: dict, instruction: str) -> gtypes.GenerateContentConfig:
        return gtypes.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            system_instruction=instruction,
        )

    def classify(self, text: str) -> DocClassification:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:4000],
            config=self._config(DocClassification.model_json_schema(), CLASSIFY_INSTRUCTION),
        )
        return DocClassification.model_validate_json(resp.text)

    def summarise_tier1(self, text: str) -> Tier1Card:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:8000],
            config=self._config(Tier1Card.model_json_schema(), TIER1_INSTRUCTION),
        )
        card = Tier1Card.model_validate_json(resp.text)
        card.disclaimer = DISCLAIMER
        return card

    def summarise_progress_claim(self, text: str) -> ProgressClaimCard:
        resp = self.client.models.generate_content(
            model=self.model,
            contents=text[:8000],
            config=self._config(ProgressClaimCard.model_json_schema(), PROGRESS_CLAIM_INSTRUCTION),
        )
        card = ProgressClaimCard.model_validate_json(resp.text)
        card.disclaimer = DISCLAIMER
        return card
```

- [ ] **Step 2: Verify import (no API key needed for import check)**

```bash
cd backend && python -c "from backend.llm.gemini import GeminiProvider; print('GeminiProvider imports OK')"
```

---

## Task 6: Classification + Summarisation Pipeline

**Files:**
- Create: `backend/pipeline/classify.py`
- Create: `backend/pipeline/summarise.py`
- Create: `tests/test_classification.py`
- Create: `tests/test_pipeline.py`

**Interfaces:**
- Consumes: `LLMProvider`, `DocClassification`, `Tier1Card`, `ProgressClaimCard`
- Produces: `classify_document(text, provider) -> DocClassification`; `summarise_document(text, classification, provider) -> Tier1Card | ProgressClaimCard`

- [ ] **Step 1: Write failing test for classification**

```python
# tests/test_classification.py
from backend.pipeline.classify import classify_document
from backend.models.schemas import DocType

def test_classify_progress_claim(mock_provider):
    text = "PROGRESS CLAIM No. 5 - For work completed during May 2026"
    result = classify_document(text, mock_provider)
    assert result.doc_type == DocType.PROGRESS_CLAIM
    assert result.confidence > 0.5

def test_classify_unknown_graceful(mock_provider):
    text = "This document contains random text with no construction indicators."
    result = classify_document(text, mock_provider)
    assert result.doc_type == DocType.UNKNOWN
    assert isinstance(result.confidence, float)

def test_classify_handles_provider_error(mock_provider, monkeypatch):
    def bad_classify(text):
        raise RuntimeError("provider down")
    monkeypatch.setattr(mock_provider, "classify", bad_classify)
    result = classify_document("some text", mock_provider)
    assert result.doc_type == DocType.UNKNOWN
    assert result.confidence == 0.0
```

- [ ] **Step 2: Run failing test**

```bash
cd backend && python -m pytest ../tests/test_classification.py -v
# Expected: ImportError
```

- [ ] **Step 3: Write backend/pipeline/classify.py**

```python
from backend.llm.base import LLMProvider
from backend.models.schemas import DocClassification, DocType

def classify_document(text: str, provider: LLMProvider) -> DocClassification:
    try:
        return provider.classify(text)
    except Exception as exc:
        return DocClassification(
            doc_type=DocType.UNKNOWN,
            confidence=0.0,
            reasoning=f"Classification failed: {exc}",
        )
```

- [ ] **Step 4: Run classification tests**

```bash
cd backend && python -m pytest ../tests/test_classification.py -v
# Expected: PASSED
```

- [ ] **Step 5: Write failing test for summarisation**

```python
# tests/test_pipeline.py
from backend.pipeline.classify import classify_document
from backend.pipeline.summarise import summarise_document
from backend.models.schemas import DocType, ProgressClaimCard, Tier1Card, DISCLAIMER

def test_summarise_progress_claim_returns_enriched_card(mock_provider):
    text = "PROGRESS CLAIM No. 5 - Claimed Amount: $50,000.00"
    classification = classify_document(text, mock_provider)
    card = summarise_document(text, classification, mock_provider)
    assert isinstance(card, ProgressClaimCard)
    assert card.doc_type == DocType.PROGRESS_CLAIM
    assert card.disclaimer == DISCLAIMER
    assert "The document states" in card.plain_summary

def test_summarise_unknown_returns_tier1_card(mock_provider):
    text = "Random text with no clear document type."
    from backend.models.schemas import DocClassification
    classification = DocClassification(doc_type=DocType.UNKNOWN, confidence=0.3, reasoning="unclear")
    card = summarise_document(text, classification, mock_provider)
    assert isinstance(card, Tier1Card)
    assert card.disclaimer == DISCLAIMER

def test_summarise_handles_provider_error(mock_provider, monkeypatch):
    def bad_summarise(text):
        raise RuntimeError("provider down")
    monkeypatch.setattr(mock_provider, "summarise_progress_claim", bad_summarise)
    from backend.models.schemas import DocClassification
    classification = DocClassification(doc_type=DocType.PROGRESS_CLAIM, confidence=0.9, reasoning="ok")
    card = summarise_document("PROGRESS CLAIM", classification, mock_provider)
    assert card.doc_type == DocType.UNKNOWN  # graceful fallback
    assert card.disclaimer == DISCLAIMER
```

- [ ] **Step 6: Run failing test**

```bash
cd backend && python -m pytest ../tests/test_pipeline.py -v
# Expected: ImportError
```

- [ ] **Step 7: Write backend/pipeline/summarise.py**

```python
from backend.llm.base import LLMProvider
from backend.models.schemas import (
    DocClassification, DocType, Tier1Card, ProgressClaimCard, DISCLAIMER
)

def summarise_document(
    text: str,
    classification: DocClassification,
    provider: LLMProvider,
) -> Tier1Card | ProgressClaimCard:
    doc_type = classification.doc_type
    try:
        if doc_type == DocType.PROGRESS_CLAIM:
            card = provider.summarise_progress_claim(text)
        else:
            card = provider.summarise_tier1(text)
    except Exception as exc:
        return Tier1Card(
            doc_type=DocType.UNKNOWN,
            confidence=0.0,
            plain_summary=f"The document could not be summarised. A processing error occurred.",
            notable_observations=[],
            disclaimer=DISCLAIMER,
        )
    card.doc_type = doc_type
    card.confidence = classification.confidence
    card.disclaimer = DISCLAIMER
    return card
```

- [ ] **Step 8: Run all pipeline tests**

```bash
cd backend && python -m pytest ../tests/test_classification.py ../tests/test_pipeline.py -v
# Expected: all PASSED
```

---

## Task 7: Database + API Routes + Wire main.py

**Files:**
- Create: `backend/db/database.py`
- Create: `backend/db/models.py`
- Create: `backend/api/routes.py`
- Modify: `backend/main.py` (add router)
- Create: `uploads/` directory

**Interfaces:**
- Produces: `POST /api/upload` → `ProcessedDocument`; `GET /api/documents/{id}` → `ProcessedDocument`

- [ ] **Step 1: Write backend/db/database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "sqlite:///./documents.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 2: Write backend/db/models.py**

```python
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime
from backend.db.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    doc_type = Column(String(64), nullable=False)
    processed_at = Column(DateTime, default=datetime.utcnow)
    card_json = Column(Text, nullable=False)
```

- [ ] **Step 3: Write backend/api/routes.py**

```python
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.config import get_provider
from backend.db.database import get_db, engine
from backend.db import models as db_models
from backend.extraction.pdf import extract_text
from backend.models.schemas import (
    DocType, ProcessedDocument, ProgressClaimCard, Tier1Card
)
from backend.pipeline.classify import classify_document
from backend.pipeline.summarise import summarise_document

db_models.Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/api")
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload", response_model=ProcessedDocument)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    doc_id = str(uuid.uuid4())
    pdf_path = UPLOAD_DIR / f"{doc_id}.pdf"
    pdf_path.write_bytes(await file.read())

    text = extract_text(pdf_path)
    provider = get_provider()
    classification = classify_document(text, provider)
    card = summarise_document(text, classification, provider)

    now = datetime.now(timezone.utc)
    record = db_models.Document(
        id=doc_id,
        filename=file.filename,
        doc_type=card.doc_type.value,
        processed_at=now,
        card_json=card.model_dump_json(),
    )
    db.add(record)
    db.commit()

    return ProcessedDocument(
        id=doc_id,
        filename=file.filename,
        processed_at=now.isoformat(),
        card=card,
    )

@router.get("/documents/{doc_id}", response_model=ProcessedDocument)
def get_document(doc_id: str, db: Session = Depends(get_db)):
    record = db.query(db_models.Document).filter(db_models.Document.id == doc_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Document not found.")
    data = json.loads(record.card_json)
    if data.get("doc_type") == DocType.PROGRESS_CLAIM.value:
        card = ProgressClaimCard.model_validate(data)
    else:
        card = Tier1Card.model_validate(data)
    return ProcessedDocument(
        id=record.id,
        filename=record.filename,
        processed_at=record.processed_at.isoformat(),
        card=card,
    )
```

- [ ] **Step 4: Update backend/main.py to mount the router**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes import router

app = FastAPI(title="QLD Construction Document Summariser")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok"}
```

- [ ] **Step 5: Start backend and smoke-test upload endpoint**

```bash
# Terminal 1: start backend
cd backend && uvicorn backend.main:app --reload --port 8000

# Terminal 2: test with curl (use any small PDF)
curl -X POST http://localhost:8000/api/upload \
  -F "file=@../samples/synthetic_progress_claim.pdf" \
  -H "accept: application/json"
# Expected: JSON with id, filename, processed_at, card fields
# (samples don't exist yet — this test is done after Task 9)
```

---

## Task 8: Synthetic Sample PDF Generation

**Files:**
- Create: `samples/gen_samples.py`
- Create: `samples/synthetic_progress_claim.pdf`
- Create: `samples/synthetic_tax_invoice.pdf`
- Create: `samples/synthetic_subcontract.pdf`

**Interfaces:**
- Produces: Three synthetic PDFs used by all tests; no real client data

- [ ] **Step 1: Write samples/gen_samples.py**

```python
"""Generate synthetic Queensland construction document PDFs for testing.
All data is fictional. Never use real client documents.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

OUT = Path(__file__).parent

def make_progress_claim():
    path = OUT / "synthetic_progress_claim.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 780, "PROGRESS CLAIM No. 5")
    c.setFont("Helvetica", 11)
    c.drawString(50, 760, "QBCC Form 3 — Building Industry Fairness Act 2017 (Qld)")
    c.drawString(50, 740, "")
    c.drawString(50, 720, "From:  BuildRight Pty Ltd  ABN: 12 345 678 901")
    c.drawString(50, 705, "To:    Apex Constructions Pty Ltd  ABN: 98 765 432 100")
    c.drawString(50, 685, "Project:  Riverside Apartments, 42 River St, Brisbane QLD 4000")
    c.drawString(50, 670, "Contract No:  APC-2024-017")
    c.drawString(50, 650, "Claim Date:  30 May 2026")
    c.drawString(50, 635, "Claim Period: 1 May 2026 to 31 May 2026")
    c.drawString(50, 610, "")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 595, "Payment Claim Summary")
    c.setFont("Helvetica", 11)
    c.drawString(50, 578, "Work Completed to Date:          $320,000.00")
    c.drawString(50, 563, "Previously Claimed:              $270,000.00")
    c.drawString(50, 548, "This Claim (ex GST):             $50,000.00")
    c.drawString(50, 533, "Retention (5%):                  $2,500.00")
    c.drawString(50, 518, "GST (10%):                       $4,750.00")
    c.drawString(50, 503, "Total Amount Claimed (inc GST):  $52,250.00")
    c.drawString(50, 483, "")
    c.drawString(50, 468, "Supporting documentation attached: Schedule of values, site photos")
    c.drawString(50, 453, "Subcontractor declares all workers and sub-subcontractors have been paid.")
    c.save()
    print(f"Written: {path}")

def make_tax_invoice():
    path = OUT / "synthetic_tax_invoice.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 780, "TAX INVOICE")
    c.setFont("Helvetica", 11)
    c.drawString(50, 760, "Invoice No:  INV-2026-0042")
    c.drawString(50, 745, "Date:  15 June 2026")
    c.drawString(50, 725, "From:  Steelwork Solutions Pty Ltd  ABN: 55 111 222 333")
    c.drawString(50, 710, "To:    BuildRight Pty Ltd  ABN: 12 345 678 901")
    c.drawString(50, 690, "Description: Supply and install structural steel — Level 3")
    c.drawString(50, 675, "Project:  Riverside Apartments, 42 River St, Brisbane")
    c.drawString(50, 655, "")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 638, "Line Items")
    c.setFont("Helvetica", 11)
    c.drawString(50, 623, "Structural steel supply:    $28,000.00")
    c.drawString(50, 608, "Installation labour:        $12,000.00")
    c.drawString(50, 593, "")
    c.drawString(50, 578, "Subtotal (ex GST):          $40,000.00")
    c.drawString(50, 563, "GST (10%):                  $4,000.00")
    c.drawString(50, 548, "Total Amount Due:           $44,000.00")
    c.drawString(50, 528, "")
    c.drawString(50, 513, "Payment Terms: 30 days from invoice date")
    c.drawString(50, 498, "BSB: 062-000  Account: 12345678")
    c.save()
    print(f"Written: {path}")

def make_subcontract():
    path = OUT / "synthetic_subcontract.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 780, "SUBCONTRACT AGREEMENT")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 760, "QBCC Commercial Subcontract (Simplified)")
    c.setFont("Helvetica", 11)
    c.drawString(50, 740, "")
    c.drawString(50, 725, "Head Contractor: Apex Constructions Pty Ltd  ABN: 98 765 432 100")
    c.drawString(50, 710, "Subcontractor:   BuildRight Pty Ltd  ABN: 12 345 678 901")
    c.drawString(50, 690, "Project:  Riverside Apartments, 42 River St, Brisbane QLD 4000")
    c.drawString(50, 675, "Contract No:  APC-2024-017")
    c.drawString(50, 655, "")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 640, "Scope of Works")
    c.setFont("Helvetica", 11)
    c.drawString(50, 625, "Supply, fabricate, and install all reinforced concrete works — Levels 1-5.")
    c.drawString(50, 610, "")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 595, "Contract Sum and Payment")
    c.setFont("Helvetica", 11)
    c.drawString(50, 580, "Contract Sum (ex GST): $850,000.00")
    c.drawString(50, 565, "Payment: Progress claims submitted monthly per schedule of values.")
    c.drawString(50, 550, "Retention: 5% of each payment claim, released at Practical Completion.")
    c.drawString(50, 535, "")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 520, "Key Dates")
    c.setFont("Helvetica", 11)
    c.drawString(50, 505, "Commencement Date: 1 March 2026")
    c.drawString(50, 490, "Date for Practical Completion: 28 February 2027")
    c.drawString(50, 475, "Defects Liability Period: 12 months after Practical Completion")
    c.drawString(50, 455, "")
    c.drawString(50, 440, "Signed: [Authorised Representative — Apex Constructions Pty Ltd]")
    c.drawString(50, 425, "Signed: [Authorised Representative — BuildRight Pty Ltd]")
    c.save()
    print(f"Written: {path}")

if __name__ == "__main__":
    make_progress_claim()
    make_tax_invoice()
    make_subcontract()
    print("All synthetic samples generated.")
```

- [ ] **Step 2: Generate samples**

```bash
cd backend && python ../samples/gen_samples.py
# Expected: three PDFs created in samples/
ls ../samples/*.pdf
```

---

## Task 9: End-to-End Test + Extraction Tests Against Samples

**Files:**
- Create: `tests/test_e2e.py`
- Expand: `tests/test_extraction.py` (add sample-based tests)

- [ ] **Step 1: Add sample-based extraction tests**

```python
# Append to tests/test_extraction.py
def test_extract_progress_claim_sample(sample_progress_claim_pdf):
    if not sample_progress_claim_pdf.exists():
        pytest.skip("Synthetic samples not yet generated; run samples/gen_samples.py")
    text = extract_text(sample_progress_claim_pdf)
    assert "PROGRESS CLAIM" in text
    assert "50,000" in text

def test_extract_tax_invoice_sample(sample_tax_invoice_pdf):
    if not sample_tax_invoice_pdf.exists():
        pytest.skip("Synthetic samples not yet generated")
    text = extract_text(sample_tax_invoice_pdf)
    assert "TAX INVOICE" in text
    assert "44,000" in text
```

- [ ] **Step 2: Write tests/test_e2e.py**

```python
# tests/test_e2e.py
import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import patch
from backend.main import app

client = TestClient(app)
SAMPLES = Path(__file__).parent.parent / "samples"

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}

def test_upload_rejects_non_pdf():
    resp = client.post("/api/upload", files={"file": ("test.txt", b"not a pdf", "text/plain")})
    assert resp.status_code == 400

@pytest.mark.skipif(
    not (SAMPLES / "synthetic_progress_claim.pdf").exists(),
    reason="Synthetic samples not generated yet"
)
def test_upload_progress_claim(mock_provider):
    pdf_path = SAMPLES / "synthetic_progress_claim.pdf"
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf_path, "rb") as f:
            resp = client.post("/api/upload", files={"file": ("synthetic_progress_claim.pdf", f, "application/pdf")})
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"]
    assert data["card"]["doc_type"] == "progress_claim"
    assert data["card"]["disclaimer"] == "This is a summary tool, not advice. Verify all figures and details against the original document."
    assert "plain_summary" in data["card"]

@pytest.mark.skipif(
    not (SAMPLES / "synthetic_tax_invoice.pdf").exists(),
    reason="Synthetic samples not generated yet"
)
def test_upload_tax_invoice(mock_provider):
    pdf_path = SAMPLES / "synthetic_tax_invoice.pdf"
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf_path, "rb") as f:
            resp = client.post("/api/upload", files={"file": ("synthetic_tax_invoice.pdf", f, "application/pdf")})
    assert resp.status_code == 200
    data = resp.json()
    assert data["card"]["disclaimer"]

@pytest.mark.skipif(
    not (SAMPLES / "synthetic_progress_claim.pdf").exists(),
    reason="Synthetic samples not generated yet"
)
def test_get_document_after_upload(mock_provider):
    pdf_path = SAMPLES / "synthetic_progress_claim.pdf"
    with patch("backend.api.routes.get_provider", return_value=mock_provider):
        with open(pdf_path, "rb") as f:
            upload_resp = client.post("/api/upload", files={"file": ("synthetic_progress_claim.pdf", f, "application/pdf")})
    doc_id = upload_resp.json()["id"]
    get_resp = client.get(f"/api/documents/{doc_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == doc_id

def test_get_nonexistent_document():
    resp = client.get("/api/documents/does-not-exist")
    assert resp.status_code == 404
```

- [ ] **Step 3: Run full test suite**

```bash
cd backend && python -m pytest ../tests/ -v
# Expected: all tests PASS (e2e tests skip if samples not generated yet)
```

- [ ] **Step 4: Generate samples and re-run**

```bash
cd backend && python ../samples/gen_samples.py
python -m pytest ../tests/ -v
# Expected: all tests PASS including e2e
```

---

## Task 10: Frontend Scaffold (Next.js + Tailwind + shadcn/ui)

**Files:**
- Create: `frontend/` — full Next.js project
- Create: `frontend/app/globals.css` — Neo Kinpaku design tokens

- [ ] **Step 1: Initialise Next.js project**

```bash
cd C:\dev\Project
npx create-next-app@latest frontend \
  --typescript \
  --tailwind \
  --eslint \
  --app \
  --src-dir=false \
  --import-alias="@/*" \
  --no-git
```

- [ ] **Step 2: Initialise shadcn/ui**

```bash
cd frontend && npx shadcn@latest init
# When prompted:
#   Style: Default
#   Base color: Neutral
#   CSS variables: yes
```

- [ ] **Step 3: Add shadcn/ui components needed**

```bash
cd frontend
npx shadcn@latest add badge card separator scroll-area
npm install lucide-react
```

- [ ] **Step 4: Add Neo Kinpaku CSS tokens to app/globals.css**

Replace or augment with these custom properties (keep Tailwind directives):

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  /* Neo Kinpaku — dark lacquer surfaces */
  --ks-lacquer:        oklch(7% 0.006 95);
  --ks-lacquer-deep:   oklch(4% 0.004 95);
  --ks-raised:         oklch(11% 0.006 95);
  --ks-graphite:       oklch(15% 0.008 95);

  /* Gold accent */
  --ks-gold:           oklch(84% 0.19 80.46);
  --ks-gold-pale:      oklch(86% 0.07 84);
  --ks-gold-deep:      oklch(61% 0.085 78);

  /* Rules */
  --ks-rule:           oklch(78% 0 0 / 0.16);
  --ks-rule-strong:    oklch(74% 0.09 82 / 0.6);

  /* Text */
  --ks-champagne:      oklch(91% 0 0);
  --ks-text:           oklch(88% 0 0);
  --ks-muted:          oklch(72% 0 0);
  --ks-faint:          oklch(62% 0 0);

  /* State */
  --ks-patina:         oklch(70% 0.12 188);
  --ks-warning:        oklch(58% 0.15 35);
}

body {
  background-color: var(--ks-lacquer);
  color: var(--ks-text);
  font-family: "Albert Sans", "Avenir Next", "Helvetica Neue", Arial, system-ui, sans-serif;
}
```

- [ ] **Step 5: Verify dev server starts**

```bash
cd frontend && npm run dev
# Visit http://localhost:3000 — default Next.js page loads
```

---

## Task 11: Frontend Components

**Files:**
- Create: `frontend/lib/api.ts`
- Create: `frontend/components/upload-zone.tsx`
- Create: `frontend/components/document-viewer.tsx`
- Create: `frontend/components/summary-card.tsx`
- Create: `frontend/components/flags-panel.tsx`
- Create: `frontend/components/disclaimer-footer.tsx`
- Modify: `frontend/app/layout.tsx`
- Modify: `frontend/app/page.tsx`

**Interfaces:**
- Consumes: `types.ts` types; backend at `http://localhost:8000/api`
- Produces: Running two-pane UI at http://localhost:3000

- [ ] **Step 1: Write frontend/lib/api.ts**

```typescript
import { ProcessedDocument } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function uploadDocument(file: File): Promise<ProcessedDocument> {
  const form = new FormData();
  form.append("file", file);
  const resp = await fetch(`${API_BASE}/api/upload`, { method: "POST", body: form });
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
```

- [ ] **Step 2: Write frontend/components/disclaimer-footer.tsx**

```tsx
export function DisclaimerFooter() {
  return (
    <footer
      className="w-full px-6 py-3 text-center text-xs border-t"
      style={{
        background: "var(--ks-lacquer-deep)",
        borderColor: "var(--ks-rule)",
        color: "var(--ks-muted)",
      }}
    >
      This is a summary tool, not advice. Verify all figures and details against the original document.
    </footer>
  );
}
```

- [ ] **Step 3: Write frontend/components/upload-zone.tsx**

```tsx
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
    (file: File) => { if (file.type === "application/pdf") onFile(file); },
    [onFile]
  );

  return (
    <label
      className="flex flex-col items-center justify-center gap-3 h-48 rounded cursor-pointer transition-colors"
      style={{
        border: `1px dashed ${dragging ? "var(--ks-gold)" : "var(--ks-rule-strong)"}`,
        background: dragging ? "oklch(84% 0.19 80.46 / 0.06)" : "var(--ks-raised)",
      }}
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        const file = e.dataTransfer.files[0];
        if (file) handle(file);
      }}
    >
      <Upload size={28} style={{ color: "var(--ks-gold)" }} />
      <span style={{ color: "var(--ks-text)" }} className="text-sm font-medium">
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
        onChange={(e) => { const f = e.target.files?.[0]; if (f) handle(f); }}
      />
    </label>
  );
}
```

- [ ] **Step 4: Write frontend/components/document-viewer.tsx**

```tsx
interface Props { file: File | null; }

export function DocumentViewer({ file }: Props) {
  if (!file) {
    return (
      <div
        className="flex items-center justify-center h-full rounded text-sm"
        style={{ background: "var(--ks-raised)", color: "var(--ks-faint)", border: "1px solid var(--ks-rule)" }}
      >
        Source document will appear here
      </div>
    );
  }
  const url = URL.createObjectURL(file);
  return (
    <iframe
      src={url}
      className="w-full h-full rounded"
      style={{ border: "1px solid var(--ks-rule)" }}
      title="Source document"
    />
  );
}
```

- [ ] **Step 5: Write frontend/components/flags-panel.tsx**

```tsx
import { Flag } from "@/lib/types";
import { AlertCircle, Info } from "lucide-react";

interface Props { flags: Flag[]; }

export function FlagsPanel({ flags }: Props) {
  if (!flags.length) return null;
  return (
    <section>
      <h3 className="text-xs font-mono uppercase tracking-widest mb-3" style={{ color: "var(--ks-muted)" }}>
        Flags for your review
      </h3>
      <ul className="flex flex-col gap-2">
        {flags.map((f, i) => (
          <li
            key={i}
            className="flex gap-3 rounded p-3 text-sm"
            style={{
              background: "var(--ks-graphite)",
              border: `1px solid ${f.severity === "review" ? "var(--ks-warning)" : "var(--ks-rule)"}`,
              color: "var(--ks-text)",
            }}
          >
            {f.severity === "review"
              ? <AlertCircle size={16} style={{ color: "var(--ks-warning)", flexShrink: 0 }} />
              : <Info size={16} style={{ color: "var(--ks-gold)", flexShrink: 0 }} />
            }
            <div>
              <p>{f.observation}</p>
              <p className="text-xs mt-1" style={{ color: "var(--ks-faint)" }}>
                Source: {f.source_text}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
```

- [ ] **Step 6: Write frontend/components/summary-card.tsx**

```tsx
import { SummaryCard as SummaryCardType, isProgressClaim, MonetaryAmount } from "@/lib/types";
import { FlagsPanel } from "./flags-panel";

function AmountRow({ a }: { a: MonetaryAmount }) {
  return (
    <div className="flex justify-between py-1 text-sm border-b" style={{ borderColor: "var(--ks-rule)" }}>
      <span style={{ color: "var(--ks-muted)" }}>{a.label}</span>
      <span style={{ color: "var(--ks-champagne)" }}>
        {a.amount != null ? `$${a.amount.toLocaleString("en-AU", { minimumFractionDigits: 2 })}` : "—"}
      </span>
    </div>
  );
}

interface Props { card: SummaryCardType; }

export function SummaryCard({ card }: Props) {
  const isPc = isProgressClaim(card);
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
        <span
          className="text-xs font-mono px-2 py-1 rounded shrink-0"
          style={{ background: "var(--ks-graphite)", color: "var(--ks-muted)" }}
        >
          {Math.round(card.confidence * 100)}% conf.
        </span>
      </div>

      {/* Parties */}
      {card.parties.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>Parties</h3>
          {card.parties.map((p, i) => (
            <div key={i} className="text-sm py-1" style={{ color: "var(--ks-text)" }}>
              <span style={{ color: "var(--ks-muted)" }}>{p.role}: </span>
              {p.name ?? "—"}{p.abn ? ` · ABN ${p.abn}` : ""}
            </div>
          ))}
        </section>
      )}

      {/* Dates */}
      {card.dates.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>Dates</h3>
          {card.dates.map((d, i) => (
            <div key={i} className="flex justify-between text-sm py-1" style={{ borderBottom: "1px solid var(--ks-rule)" }}>
              <span style={{ color: "var(--ks-muted)" }}>{d.label}</span>
              <span style={{ color: "var(--ks-champagne)" }}>{d.value}</span>
            </div>
          ))}
        </section>
      )}

      {/* Monetary amounts */}
      {card.monetary_amounts.length > 0 && (
        <section>
          <h3 className="text-xs font-mono uppercase tracking-widest mb-2" style={{ color: "var(--ks-muted)" }}>Amounts</h3>
          {card.monetary_amounts.map((a, i) => <AmountRow key={i} a={a} />)}
        </section>
      )}

      {/* Tier-2: Progress Claim extras */}
      {isPc && (card.work_completed_to_date || card.this_claim || card.total_with_gst) && (
        <section
          className="rounded p-3"
          style={{ background: "var(--ks-graphite)", border: "1px solid var(--ks-rule-strong)" }}
        >
          <h3 className="text-xs font-mono uppercase tracking-widest mb-3" style={{ color: "var(--ks-gold)" }}>
            Progress Claim Detail
          </h3>
          {card.claim_period && (
            <div className="text-sm mb-2" style={{ color: "var(--ks-muted)" }}>
              Period: <span style={{ color: "var(--ks-text)" }}>{card.claim_period}</span>
            </div>
          )}
          {card.work_completed_to_date && <AmountRow a={card.work_completed_to_date} />}
          {card.previously_claimed && <AmountRow a={card.previously_claimed} />}
          {card.this_claim && <AmountRow a={card.this_claim} />}
          {card.retention_amount && <AmountRow a={card.retention_amount} />}
          {card.gst_amount && <AmountRow a={card.gst_amount} />}
          {card.total_with_gst && (
            <div className="flex justify-between py-2 text-sm font-semibold mt-1" style={{ color: "var(--ks-champagne)" }}>
              <span>{card.total_with_gst.label}</span>
              <span>${card.total_with_gst.amount?.toLocaleString("en-AU", { minimumFractionDigits: 2 }) ?? "—"}</span>
            </div>
          )}
          {card.contract_reference && (
            <p className="text-xs mt-2" style={{ color: "var(--ks-muted)" }}>
              Contract ref: {card.contract_reference}
            </p>
          )}
          {card.qbcc_form_number && (
            <p className="text-xs" style={{ color: "var(--ks-muted)" }}>
              QBCC Form: {card.qbcc_form_number}
            </p>
          )}
        </section>
      )}

      {/* Flags */}
      <FlagsPanel flags={card.notable_observations} />

      {/* Disclaimer */}
      <p className="text-xs italic" style={{ color: "var(--ks-faint)" }}>{card.disclaimer}</p>
    </div>
  );
}
```

- [ ] **Step 7: Write frontend/app/layout.tsx**

```tsx
import type { Metadata } from "next";
import "./globals.css";
import { DisclaimerFooter } from "@/components/disclaimer-footer";

export const metadata: Metadata = {
  title: "Construction Document Summariser",
  description: "Upload QLD construction documents for plain-language summaries.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="flex flex-col min-h-screen" style={{ background: "var(--ks-lacquer)" }}>
        <main className="flex-1">{children}</main>
        <DisclaimerFooter />
      </body>
    </html>
  );
}
```

- [ ] **Step 8: Write frontend/app/page.tsx**

```tsx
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
    <div className="flex flex-col h-screen">
      {/* Top bar */}
      <header
        className="px-6 py-4 flex items-center gap-4 border-b shrink-0"
        style={{ background: "var(--ks-lacquer-deep)", borderColor: "var(--ks-rule)" }}
      >
        <h1 className="text-sm font-mono uppercase tracking-widest" style={{ color: "var(--ks-gold)" }}>
          Construction Document Summariser
        </h1>
        <span className="text-xs" style={{ color: "var(--ks-muted)" }}>Queensland · Summariser only</span>
      </header>

      {/* Two-pane workspace */}
      <div className="flex flex-1 overflow-hidden gap-0">
        {/* Left pane — source document */}
        <div
          className="flex flex-col w-1/2 p-5 gap-4 overflow-auto border-r"
          style={{ background: "var(--ks-lacquer)", borderColor: "var(--ks-rule)" }}
        >
          <UploadZone onFile={handleFile} loading={loading} />
          <div className="flex-1 min-h-0">
            <DocumentViewer file={file} />
          </div>
        </div>

        {/* Right pane — summary card */}
        <div
          className="w-1/2 overflow-auto p-5"
          style={{ background: "var(--ks-lacquer)" }}
        >
          {error && (
            <p className="text-sm rounded p-3 mb-4" style={{ background: "var(--ks-graphite)", color: "var(--ks-warning)" }}>
              {error}
            </p>
          )}
          {loading && (
            <p className="text-sm" style={{ color: "var(--ks-muted)" }}>Analysing document…</p>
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
```

- [ ] **Step 9: Start both servers and verify end-to-end**

```bash
# Terminal 1 — backend
cd backend && uvicorn backend.main:app --reload --port 8000

# Terminal 2 — frontend
cd frontend && npm run dev
```

Open http://localhost:3000. Upload one of the synthetic PDFs from `samples/`. Verify:
- Left pane shows the PDF
- Right pane shows the summary card with doc_type, parties, amounts
- Progress claim card shows the Tier-2 fields
- Disclaimer appears at bottom of card and in footer
- No "you owe", "reject", "approve" language anywhere in the output

---

## Task 12: Run Full Test Suite + Write Reports

**Files:**
- Create: `tests/report.md`
- Create: `docs/build-summary.md`

- [ ] **Step 1: Run full test suite and capture output**

```bash
cd backend && python -m pytest ../tests/ -v --tb=short 2>&1 | tee ../tests/pytest-output.txt
```

- [ ] **Step 2: Write tests/report.md from output**

Template:
```markdown
# QA Test Report — QLD Construction Document Summariser
Generated: [date]
Runner: pytest [version]

## Results

| Test | Status |
|------|--------|
| test_extraction.py::test_extract_text_returns_string | PASS |
| ... | ... |

## Summary
- Total: N
- Passed: N
- Failed: 0
- Skipped: 0

## Notes
All tests run against synthetic documents in samples/. No real client data used.
```

- [ ] **Step 3: Write docs/build-summary.md**

```markdown
# Build Summary — QLD Construction Document Summariser

## What was built
A full-stack MVP with FastAPI backend and Next.js frontend. Accepts PDF upload,
extracts text via PyMuPDF, classifies and summarises via pluggable LLMProvider
(Gemini Flash-Lite or Ollama), stores results in SQLite, and renders a two-pane
review workspace.

## Key decisions
- Text extraction before any LLM call; pdfplumber fallback for tables/scanned docs
- LLMProvider abstraction: swap Gemini ↔ Ollama via LLM_PROVIDER env var
- Structured output (response_schema) on all Gemini calls — no regex parsing
- Tier-1 general card for all doc types; Tier-2 enriched schema for progress claims only
- Accountability firewall enforced in prompts and UI copy: no validity verdicts, no deadlines

## How to run
### Backend
\`\`\`bash
cd backend
cp .env.example .env          # add GEMINI_API_KEY if using Gemini
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
\`\`\`

### Frontend
\`\`\`bash
cd frontend
npm install
npm run dev
\`\`\`

Open http://localhost:3000.

### Tests
\`\`\`bash
cd backend
python ../samples/gen_samples.py    # generate synthetic PDFs first
python -m pytest ../tests/ -v
\`\`\`

### Switch LLM provider
\`\`\`
LLM_PROVIDER=gemini   GEMINI_API_KEY=xxx uvicorn backend.main:app --port 8000
LLM_PROVIDER=ollama   OLLAMA_MODEL=llama3.2 uvicorn backend.main:app --port 8000
\`\`\`

## Residual risks / next steps
- Gemini Flash-Lite model name may need updating if Google deprecates it
- Long documents (full subcontracts) not yet chunked — add section summarisation for >8k tokens
- Vision path (scanned PDFs) not yet implemented — extraction returns empty and falls back to error card
- No authentication on upload endpoint
```

- [ ] **Step 4: Final verification checklist**

- [ ] `GET /health` returns 200
- [ ] Upload synthetic_progress_claim.pdf → Tier-2 card with claim fields
- [ ] Upload synthetic_tax_invoice.pdf → Tier-1 card labelled tax_invoice
- [ ] Upload synthetic_subcontract.pdf → Tier-1 card labelled subcontract
- [ ] All pytest tests pass
- [ ] No output contains "valid", "compliant", "you owe", "approve", "reject", "due by"
- [ ] Disclaimer appears on every card

---

## Self-Review Against Spec

| Requirement | Covered by |
|-------------|------------|
| Text extraction first, vision fallback | Task 3 (pdf.py) |
| LLMProvider abstraction | Task 4-5 (base, ollama, gemini) |
| Enforced structured output | Tasks 5, 6 (response_schema) |
| Pydantic-validated cards only | Task 2 (schemas), Task 6 (pipeline) |
| Tier-1 general pipeline | Task 6 (classify + summarise) |
| Tier-2 progress claim | Task 2 + 6 (ProgressClaimCard) |
| Graceful degradation | Tasks 6, 7 (exception → UNKNOWN card) |
| Disclaimer on every card | Task 2 (DISCLAIMER constant), Task 11 (card + footer) |
| Accountability firewall in prompts | Tasks 4, 5 (provider system instructions) |
| SQLite persistence | Task 7 (db/models) |
| Two-pane UI | Task 11 (page.tsx) |
| Neo Kinpaku design | Task 10 (globals.css), Task 11 (all components) |
| Synthetic test samples | Task 8 (gen_samples.py) |
| pytest tests | Tasks 3, 6, 9 |
| LLM_PROVIDER env switch | Task 1 (config.py) |
| No real client data | Tasks 8, 9 (samples only) |
| Australian English | All copy uses "summarise", "organised" etc. |
| QLD jurisdiction only | prompts, UI labels |
