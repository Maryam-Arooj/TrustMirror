# MASTER_ROADMAP: TrustMirror

**Last updated:** 24 Nov 2026 · The only plan file in the project (old `PLAN.md` deleted, D-16) · Scope = approved proposal + decisions D-02 to D-15

## 1. Rule
**One phase at a time.** A phase is COMPLETE only when every validation criterion in its file passes and is tested. Otherwise it is IN PROGRESS or BLOCKED. Never start the next phase early.

## 2. Phases and dependencies
```
P01 Setup ─▶ P02 Registry+DB+Capture ─▶ P03 Discovery ─▶ P04 Domain+Content ─▶ P05 Explain+Dataset
                                                                                      │
P09 Deploy+Thesis ◀─ P08 Automation+Evaluation ◀─ P07 Web UI ◀─ P06 Judge+API (mid demo)
```
Continuous track (from P02 to P05, about 15 min a day): add suspicious links to `data/seed_links.csv` and capture them (D-04).

| Phase | Name | Dates | Depends on | Main output | Thesis |
| --- | --- | --- | --- | --- | --- |
| [P01](PHASE_01.md) | Setup & environment | 25–26 Nov | Plan approval | Repo + venv + `/health` | Ch 4.1 |
| [P02](PHASE_02.md) | Brand registry, DB, early capture | 27 Nov – 1 Dec | P01 | 10 brands in Neon, Gemini OK, snapshots | Ch 3.2, 3.9 |
| [P03](PHASE_03.md) | Discovery Agent | 2–8 Dec | P02 | Candidates per brand + count report | Ch 3.3, 4.3, 5.1 |
| [P04](PHASE_04.md) | Domain + Content Agents | 9–15 Dec | P03 | All 9 signals for any site | Ch 3.4–3.5, 4.4–4.5 |
| [P05](PHASE_05.md) | Explanations + dataset | 16–22 Dec | P04 | EN/UR reasons; 50 frozen test + ~100 train | Ch 3.7, 3.10, 4.6 |
| [P06](PHASE_06.md) | Risk Judge + API (**mid demo**) | 23–29 Dec | P05 | `/api/check` end-to-end; ML trained | Ch 3.6, 4.7–4.8, 5.2 |
| [P07](PHASE_07.md) | Web interface | 30 Dec – 5 Jan | P06 | Buyer pages, dashboard, review form | Ch 4.9 |
| [P08](PHASE_08.md) | Automation, alerts, evaluation, extension (opt.) | 6–12 Jan | P07 | Nightly runs, alerts, metrics, user study | Ch 4.10, 5.3–5.5 |
| [P09](PHASE_09.md) | Deploy, thesis, final demo | 13–19 Jan | P08 | Live app, thesis PDF, slides, video | Ch 4.11, 6, Abstract |
| Buffer | Catch-up / supervisor changes | 20–31 Jan | — | — | — |

## 3. Risk scoring reference (used in P06)
| Check | Signal rule (v1) | Weight |
| --- | --- | --- |
| Domain age | < 6 months = 1 · 6–12 months = 0.5 · > 12 months = 0 | 20 |
| Owner | hidden = 1 · visible = 0 | 10 |
| Brand name | uses a brand keyword or claims "official" but is not an official domain = 1 | 20 |
| Contact | only free email/WhatsApp, no phone and no address = 1 · partial = 0.5 | 10 |
| Payment | advance only, no COD = 1 | 15 |
| Price | max discount ≥ 50% or median ≤ 50% of the reference = 1 | 10 |
| Return policy | missing = 1 | 5 |
| Reviews | identical / same dates / generic (LLM) = 1 | 5 |
| Social links | empty or not the brand's accounts = 1 | 5 |

`Risk = 100 × Σ(w·s) ÷ Σw` (known checks only) · fewer than 4 known checks = `not_enough_data` · Low 0–29 / Medium 30–59 / High 60–100.

## 4. Supervisor checkpoints
| When | Show |
| --- | --- |
| End of P02 (1 Dec) | Repo, DB with 10 brands, captured sites; **ask about D-02/D-03** |
| End of P04 (15 Dec) | Discovery counts + agents on real sites |
| End of P06 (29 Dec) | **Mid demo** |
| End of P08 (12 Jan) | Evaluation + user study |
| P09 (19 Jan) | Final demo + thesis draft |

## 5. Cut list if behind schedule (in this order)
1. Chrome extension → 2. dashboard filters/extras → 3. ML tuning (keep basic LR + RF) → 4. reduce the test set to 40 (record it in the decision log).
**Never cut:** discovery, the 9 checks, safe fetching, scoring, explanations + disclaimer, the frozen-test-set evaluation, deployment.
