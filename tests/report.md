# QA Test Report — QLD Construction Document Summariser

Generated: 2026-08-13  
Runner: pytest 9.0.3 / Python 3.13.14

## Results

| Test | Module | Status |
|------|--------|--------|
| test_classify_progress_claim | test_classification | PASS |
| test_classify_tax_invoice | test_classification | PASS |
| test_classify_unknown_graceful | test_classification | PASS |
| test_classify_handles_provider_error | test_classification | PASS |
| test_health | test_e2e | PASS |
| test_upload_rejects_non_pdf | test_e2e | PASS |
| test_upload_progress_claim | test_e2e | PASS |
| test_upload_tax_invoice | test_e2e | PASS |
| test_upload_subcontract | test_e2e | PASS |
| test_get_document_after_upload | test_e2e | PASS |
| test_get_nonexistent_document | test_e2e | PASS |
| test_disclaimer_on_every_upload | test_e2e | PASS |
| test_extract_text_returns_string | test_extraction | PASS |
| test_extract_text_finds_keywords | test_extraction | PASS |
| test_extract_progress_claim_sample | test_extraction | PASS |
| test_extract_tax_invoice_sample | test_extraction | PASS |
| test_summarise_progress_claim_returns_enriched_card | test_pipeline | PASS |
| test_summarise_tax_invoice_returns_tier1_card | test_pipeline | PASS |
| test_summarise_unknown_returns_tier1_card | test_pipeline | PASS |
| test_summarise_handles_provider_error | test_pipeline | PASS |
| test_disclaimer_always_present | test_pipeline | PASS |

## Summary

- **Total:** 21
- **Passed:** 21
- **Failed:** 0
- **Skipped:** 0

## Coverage

| Area | Tests |
|------|-------|
| PDF text extraction (PyMuPDF primary, pdfplumber fallback) | 4 tests |
| Document classification pipeline + error handling | 4 tests |
| Summarisation pipeline (Tier-1, Tier-2, graceful degradation, disclaimer) | 5 tests |
| FastAPI endpoints (upload, retrieve, rejection, 404) | 7 tests |
| Accountability firewall (disclaimer present on every card) | 2 tests (dedicated) + implied in all upload tests |

## Notes

- All tests run against synthetic documents in `samples/` — no real client data used.
- E2E tests use `MockProvider` (patched via `unittest.mock`) — no LLM API calls during testing.
- The `test_disclaimer_always_present` and `test_disclaimer_on_every_upload` tests specifically verify the accountability firewall: the disclaimer string is present on every card for every doc type.
- Frontend build compiled successfully with zero TypeScript errors (`npm run build`).
