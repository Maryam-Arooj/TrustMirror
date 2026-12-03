# PROGRESS_TRACKER

**Last updated:** 3 Dec 2026 · Dates v3 (D-26), deadline end of March 2027
Status values: NOT STARTED · IN PROGRESS · BLOCKED · COMPLETE · SKIPPED (optional only, with reason)

| Phase | Name | Planned (v3) | Status | Validation passed | Notes |
| --- | --- | --- | --- | --- | --- |
| Planning | Specs, architecture, readiness audit | 24 Nov – 3 Dec | **COMPLETE** | Supervisor approved 3 Dec | D-17 to D-27 |
| P01 | Setup + full skeleton (no API) | 3–31 Dec | **COMPLETE** (3 Dec) | 7 / 7 | GitHub private repo; clone test passed; 37 seed links. Keep adding links until P05 (D-04) |
| P02 | Brand registry, DB, Gemini, capture | 1–7 Jan | NOT STARTED | — | Make Neon, Google AI Studio, Render accounts before 1 Jan |
| P03 | Discovery Agent | 8–17 Jan | NOT STARTED | — | |
| P04 | Domain + Content Agents | 18–31 Jan | NOT STARTED | — | |
| P05 | Explanations + dataset | 1–7 Feb | NOT STARTED | — | |
| P06 | Risk Judge + API (mid demo) | 8–14 Feb | NOT STARTED | — | |
| P07 | Web interface (mobile-first + PWA) | 15–24 Feb | NOT STARTED | — | |
| P08 | Automation, alerts, evaluation | 25 Feb – 3 Mar | NOT STARTED | — | |
| P09 | Deploy, thesis draft, demo | 4–10 Mar | NOT STARTED | — | |
| P10 | Testing, fixing, test_v2, final thesis | 11–25 Mar | NOT STARTED | — | |

## P01 validation checklist
- [x] `uvicorn backend.main:app` starts; `/health` returns 200
- [x] `/api/check` returns the final JSON shape
- [x] `tests/test_rules.py` worked examples pass (31 tests total)
- [x] Orchestrator runs end to end on stubs
- [x] `brands.csv`: 10 brands, official domains verified, >= 3 keywords each
- [x] `.env` not in git; fresh clone + install + test works (3 Dec, D:\tm_test)
- [x] `seed_links.csv` >= 30 links (37 on 3 Dec: 18 high-risk, 18 needs-check, 1 uncertain)

## Continuous track: data capture
| Date | Seed links total | Snapshots total |
| --- | --- | --- |
| 24 Nov | 7 | 0 |
| 3 Dec | 37 (all 10 brands + non-brand + other-brand clones) | 0 |

## Notes for later phases
- **P04/P06 brand check:** some clones copy brands that are NOT in our 10-brand list (Savy's, itel, Samco). The brand check must only fire for registry brands or an explicit "official" claim on a non-official domain; otherwise a real itel or Savy's site could be flagged. Add a test for this in P06.
- **P02/P03:** many copies are Shopify subdomains (`*.myshopify.com`), which the keyword generator + DNS cannot find. Record as a discovery limitation (thesis 2.4 / 6.2).
- **Pending checks:** Sapphire UK domain (sapphire-online.com?), Nishat UK (nishatlinen.uk.com vs nishatlinenuk.com), junaidjamshed.ae. Verify from each brand's own page before adding to brands.csv.
- **P04 contact check:** clones show the real brand's email (e.g. `@zellbury.com` on `zellburyonline.shop`). Flag when the contact email's domain does not match the site's domain.
- **P04 reviews check:** thousands of clones show identical 5-star reviews signed "Sarah M." (Jacana). Good test case for the reviews signal.
