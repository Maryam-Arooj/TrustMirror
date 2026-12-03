# PROGRESS_TRACKER

**Last updated:** 3 Dec 2026 · Dates v3 (D-26), deadline end of March 2027
Status values: NOT STARTED · IN PROGRESS · BLOCKED · COMPLETE · SKIPPED (optional only, with reason)

| Phase | Name | Planned (v3) | Status | Validation passed | Notes |
| --- | --- | --- | --- | --- | --- |
| Planning | Specs, architecture, readiness audit | 24 Nov – 3 Dec | **COMPLETE** | Supervisor approved 3 Dec | D-17 to D-27 |
| P01 | Setup + full skeleton (no API) | 3–31 Dec | **IN PROGRESS** | 6 / 7 | Only seed_links >= 30 left (7 now). Commit a249e6d pushed to GitHub (private). Clone test passed 3 Dec |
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
- [ ] `seed_links.csv` >= 30 links by 31 Dec (7 now)

## Continuous track: data capture
| Date | Seed links total | Snapshots total |
| --- | --- | --- |
| 24 Nov | 7 | 0 |
| 3 Dec | 7 | 0 |
