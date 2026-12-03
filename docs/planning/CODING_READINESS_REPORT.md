# CODING_READINESS_REPORT

**Date:** 24 Nov 2026 · **Reviewer:** Claude (architect role) · **For:** Maryam Arooj

## Decision: **READY WITH CONDITIONS**
Coding may start with **Phase 01 only**, after Maryam approves this plan. The conditions below are not blockers for P01, but each must be closed by the phase shown.

## Audit
| Question | Answer | Evidence |
| --- | --- | --- |
| Is the project idea fully understood? | Yes | PROJECT_OVERVIEW.md |
| Are requirements finalised? | Yes for FYP scope; 2 proposal changes await supervisor confirmation | DECISION_LOG D-02, D-03 |
| Is the architecture reviewed? | Yes, including SSRF, prompt injection, XSS, privacy | PROJECT_ARCHITECTURE.md §6 |
| Are technology choices justified? | Yes; free-tier facts checked 24 Nov 2026 | TECH_STACK.md, DECISION_LOG |
| Is the database design ready? | Yes (8 tables, indexes, storage estimate) | DATABASE_DESIGN.md |
| Are APIs specified? | Yes (JSON + pages + external calls + errors) | API_SPECIFICATION.md |
| Are all phases documented? | Yes, 9 phases with 11 sections each | PHASE_01–09.md |
| Are dependencies identified? | Yes | MASTER_ROADMAP.md §2 |
| Are risks documented? | Yes | KNOWN_ISSUES.md + each phase §8 |
| Are acceptance criteria defined? | Yes (validation + Definition of Done per phase) | Phase files §9, §11 |
| Is the development environment planned? | Yes | PHASE_01.md |
| Are major technical uncertainties resolved? | Mostly; 3 remain (below) | — |

## Conditions (must be closed)
| # | Condition | How to resolve | By |
| --- | --- | --- | --- |
| C-1 | Supervisor confirms D-02 (FastAPI+HTML instead of Next.js) and D-03 (click-only extension) | Ask Sir Tahir; record the answer in DECISION_LOG. If he wants Next.js: add ~1 week, use the buffer | End of P02 (1 Dec) |
| C-2 | Python version is confirmed to be 3.11 or 3.12 | `python --version` | P01 |
| C-3 | All 10 brand domains are verified | Manual check | P02 |
| C-4 | The Gemini free model works with the key | `test_gemini.py` | P02 |
| C-5 | Enough high-risk sites can be collected | Seed list ≥ 15 by 1 Dec, ≥ 30 by 8 Dec; if behind, adjust before P05 | P02–P05 |

## Biggest risk
**Data availability (C-5).** The code can be finished on time, but without enough real high-risk sites the evaluation, which is the heart of the thesis, will be weak. This is why capture starts in Week 1.

## Recommendation
Approve the plan → start P01 tomorrow (25 Nov).
