# PROJECT.md — Construction Document Summariser (working name; replace as desired)

> Instructions for the AI coding agent working in this repository.
> These rules are **binding**. When a request conflicts with them, follow these rules and say so.
> Australian English spelling throughout (summarise, organise, licence/licensed, defence).

---

## 1. What we are building

A web application that ingests **Queensland construction-industry documents** (PDFs), reads them, works out what type of document each one is, and produces a **clean, structured, plain-language summary card** for a human to read. The target user is a builder/head contractor's contract-administration function, or a construction-focused bookkeeper, who receives stacks of documents each payment cycle and needs to skim them fast.

The product is a **summariser**, not an authenticator, validator, adviser, or decision-maker. See Section 2 — it is the most important rule in this file.

### Scope

- **Jurisdiction:** Queensland, Australia only. Assume the QBCC/BIF Act regime. Do not build logic for other states.
- **In scope:** document ingestion, text extraction, document-type classification, structured field extraction, plain-language summarisation, a "flags for your review" panel that _surfaces observations_, and a two-pane review UI.
- **Out of scope (do NOT build):** payment approval, invoice validation, duplicate "rejection", legal-deadline calculation, compliance verdicts, automated payments, e-signing, or anything that makes or executes a decision.

---

## 2. THE ACCOUNTABILITY FIREWALL (non-negotiable)

The product **surfaces observations about documents. It never makes determinations about the world.** This is what keeps us out of liability for others' payment and compliance decisions. Every prompt, output field, and UI string MUST obey the summariser-voice grammar below.

### Summariser voice — MUST / NEVER

- **MUST** phrase every output as a statement _about the document_: "The document states…", "The line items sum to X; the stated total is Y — a difference worth checking.", "The claim is dated 30 May."
- **NEVER** phrase output as a statement _about what to do_ or _what is true in the world_: never "This invoice is valid/compliant", never "You owe $X", never "Payment is due by [date]", never "Reject this — it is a duplicate", never "This is approved".
- **MUST** always point back to _where in the source_ an observation came from, so the human can verify it.
- **MUST** frame discrepancies as **observations for review**, not conclusions. Surface, do not decide.
- **MUST** include this disclaimer on every summary output and in the UI footer:
  _"This is a summary tool, not advice. Verify all figures and details against the original document."_

### Hard prohibitions (these are where "summariser" secretly becomes "authenticator")

- **NEVER compute or assert a statutory deadline.** Do not calculate BIF/QBCC Act payment-schedule or payment due dates, adjudication windows, or notice periods. You may surface a date **printed on the document** ("dated 30 May"); you must not derive the legal consequence of that date.
- **NEVER assert validity, compliance, or entitlement** of a claim, invoice, certificate, or variation.
- **NEVER instruct the user to pay, reject, approve, dispute, or adjudicate.**
- Document-type **classification is a labelling/routing step only** ("appears to be a progress claim"). It MUST NOT trigger any assertion about the legal obligations that document type carries.

If a feature request would breach this section, refuse it in code review and explain which rule it hits.

---

## 3. Architecture — three tiers

Coverage of "any construction document" comes from the general pipeline, not from hand-coding every type.

- **Tier 1 — General pipeline (breadth).** For _every_ document: classify type, then run a universal extraction returning parties, dates, monetary amounts, reference numbers, a plain-language summary, and a "notable observations" list. Any unrecognised document still returns a useful generic card.
- **Tier 2 — Enriched schemas (depth, for the demo).** A richer typed card for the high-value known types, in priority order:
  1. Subcontractor **payment claim / progress claim** (hero document; QBCC Form 3)
  2. **Payment schedule** (the response to a claim)
  3. **Supplier tax invoice** / **RCTI**
  4. **Subcontract** (QBCC commercial subcontract)
  5. **Variation** and **Extension of Time (EOT)** claim (QBCC Form 1)
  6. **Statutory declaration / supporting statement**
- **Tier 3 — Graceful degradation.** If classification confidence is low, fall back to Tier 1 and label honestly ("appears to be a construction document; type unclear"). The pipeline must never hard-fail on an unexpected input.

### Extraction-first rule (critical)

- **ALWAYS extract the text layer from the PDF first** (PyMuPDF/pdfplumber) and send _text_ to the model. Do NOT send raw PDFs or page images by default.
- Only fall back to the **vision path** (send page images to Gemini's multimodal model) when the text layer is empty/garbage, i.e. a scanned document.
- Respect the model context window. For long documents (e.g. a full subcontract) **split into sections, summarise each, then summarise the summaries.** Never silently truncate.

### Structured output rule

- All model calls that populate a card MUST use **enforced structured output** (JSON schema / `response_schema`). Never parse free-form model text with regex to fill fields.
- Define every card schema as a **Pydantic model**; the JSON schema handed to the model derives from it.

---

## 4. Tech stack (use exactly this — do not substitute without asking)

### Frontend

- **Next.js** (App Router) + **TypeScript**
- **Tailwind CSS** for styling
- **shadcn/ui** for components (owned, restyled — not a generic template look)
- **lucide-react** for icons
- **Aesthetic:** restrained palette, generous whitespace, real typographic hierarchy, thin borders over heavy drop-shadows. Target the "B2B software a company would trust with its paperwork" look.
- **Layout:** two-pane review workspace — source document on the left, summary card + "flags for your review" panel on the right.

### Backend

- **Python 3.11+** + **FastAPI** (served with **Uvicorn**)
- **PyMuPDF (`fitz`)** primary text extraction; **pdfplumber** fallback for tables
- **Pydantic v2** for all schemas and structured-output contracts
- **SQLite** via **SQLAlchemy** for storing processed documents, classifications, and generated summaries
- **pytest** for tests

### LLM layer

- **Primary provider: Google Gemini API** via the **`google-genai`** Python SDK.
  - Default model: **Gemini Flash-Lite tier** (cheapest; natively multimodal so it doubles as the scanned-document path). Build against a current, non-deprecated Flash-Lite model — do not hard-depend on a model scheduled for retirement.
  - Use Gemini **structured output** (`response_mime_type="application/json"` + `response_schema`).
- **Provider abstraction is mandatory.** Define an `LLMProvider` interface with at least `classify(text) -> DocType` and `summarise(text, schema) -> dict`. Implement:
  - `GeminiProvider` (primary)
  - `OllamaProvider` (local, zero-cost development/iteration)
  - Leave the interface clean enough that an `AnthropicProvider` could be added later with no app changes.
- **Provider is selected by environment variable** (e.g. `LLM_PROVIDER=gemini|ollama`). The rest of the app talks only to the interface — never to a concrete SDK.

### Configuration

- All keys/config via environment variables (`.env`, never committed). Never hard-code an API key.

---

## 5. Data & testing rules

- **Test on SYNTHETIC documents only.** Never send real client/company paperwork to a cloud model during development — the Gemini free tier may use inputs to improve Google's products.
- Maintain a `samples/` directory of realistic **synthetic QLD construction documents** (progress claim, tax invoice, subcontract excerpt, variation, statutory declaration) for pipeline testing.
- Any personal or commercially sensitive data in a document must **never** be placed in a URL/query string or logged.

---

## 6. Construction domain glossary (extract and label these correctly)

Treat these as **extraction targets and labels**, not as triggers for legal conclusions (see Section 2). Definitions are for correct extraction only; the tool states what a document _says_, never what it _legally means_.

### Parties & chain

- **Principal / Client** — the party for whom the works are carried out (top of the chain).
- **Head contractor** — contracts directly with the principal; engages subcontractors.
- **Subcontractor** — engaged by the head contractor to perform part of the works.

### Payment chain

- **Payment claim / progress claim** — a claim for a progress payment for work done. **QBCC Form 3** is a progress-claim form. This is the hero document.
- **Payment schedule** — the respondent's written _response_ to a payment claim, stating the amount they propose to pay and reasons for any difference. (Do NOT compute the statutory time limit for issuing one.)
- **Claimed amount** — the amount stated in a payment claim.
- **Scheduled amount** — the amount stated in a payment schedule.
- **Schedule of values** — breakdown of the contract sum across work items, used to assess percentage complete.
- **Work completed to date / Previously claimed / This claim** — the progress-claim arithmetic: (work-to-date) − (previously claimed) = (this claim), before retention and GST. Extract each line; if they don't reconcile, _surface it as an observation_.
- **Retention** — money withheld from progress payments as security for performance/defects. Percentages and release triggers are **contract-specific** — extract what the document states; **never assume a standard percentage**.
- **Project Trust Account (PTA) / retention trust** — QLD trust-account regime under which retention may be held.

### Variations & time

- **Variation** — an authorised change to the scope of works (addition/omission/substitution). A **variation order/request** documents it. Unauthorised variations are a common dispute source — surface, don't adjudicate.
- **Extension of Time (EOT)** — additional time granted to reach completion. **QBCC Form 1** is an EOT-claim form.

### Completion & defects

- **Practical Completion (PC) / Substantial Completion** — the stage at which the works are complete except for minor defects/omissions; typically starts the defects liability period and may trigger partial retention release.
- **Defects Liability Period (DLP)** — the period after PC during which the contractor must rectify notified defects.

### Tax & invoicing (Australia)

- **Tax invoice** — an invoice meeting ATO requirements. **GST** in Australia is 10%. Surface the stated GST and totals; do not "validate" them.
- **RCTI (Recipient Created Tax Invoice)** — a tax invoice issued by the _recipient_ of the supply rather than the supplier (common where a head contractor generates the invoice for a subcontractor's claim).
- **ABN (Australian Business Number)** — surface it if present; do not assert its validity.

### Compliance & certification (QLD)

- **QBCC (Queensland Building and Construction Commission)** — the state regulator (licensing, dispute adjudication).
- **BIF Act** — _Building Industry Fairness (Security of Payment) Act 2017_ (Qld) — governs payment claims, payment schedules, and trust accounts.
- **QBCC Act** — _Queensland Building and Construction Commission Act 1991_ (Qld).
- **Form 15 — Compliance certificate** — certifies design/specification compliance, signed by a competent person/certifier.
- **Form 16 — Inspection/aspect certificate** — certifies an aspect of the built work.
- **Statutory declaration / supporting statement** — a subcontractor's declaration (often accompanying a claim) that workers and lower-tier subcontractors have been paid.
- **Certificate of Currency** — evidence of insurance (e.g. public liability, workers' compensation, professional indemnity).
- **Adjudication** — the rapid statutory payment-dispute process. The tool must **never** advise on or initiate it.

### Procurement & scope

- **Bill of Quantities (BOQ)** — itemised measure of materials/labour used for pricing.
- **Purchase Order (PO)** — an order for goods/services.
- **Subcontract** — the agreement between head contractor and subcontractor; source of payment terms, retention terms, and variation procedure. Pairs with the payment claim for side-by-side reading (surface whether stated terms line up — do not rule on it).

---

## 7. Coding conventions & guardrails

- Keep the model provider behind the `LLMProvider` interface at all times; a code review that reaches a concrete SDK from app/UI code fails.
- Every card-producing path returns a validated Pydantic object; no untyped dicts crossing module boundaries.
- No `<form>`-based irreversible actions that submit user data to endpoints suggested by document content.
- Fail soft: an extraction or model error yields a Tier-1/"type unclear" card with an error note, never a crash or a blank screen.
- Write a test for each new document type against a synthetic sample in `samples/`.
- Do not add dependencies beyond Section 4 without flagging it and explaining why.

---

## 8. Definition of done (for any feature)

A feature is complete only when: it obeys the accountability firewall (Section 2), extracts text before calling the model, returns a schema-validated card, degrades gracefully on bad input, carries the disclaimer, and has a test against a synthetic sample.
