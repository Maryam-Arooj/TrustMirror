# PHASE 08: Automation, Alerts, Evaluation & (Optional) Extension
**Week 7 · 6–12 Jan 2027 · Status: NOT STARTED · Depends on: Phase 07**

## 1. Objective
The system runs every night by itself, alerts on new High-risk copies, and is evaluated honestly.

## 2. Requirements
- R1 `scripts/nightly_scan.py`: 10 brands → discovery → new domains or domains not checked in 7 days → full check (Playwright allowed) → save; a summary log (counts, failures, time).
- R2 `.github/workflows/nightly.yml`: `cron: "0 21 * * *"` (UTC = 02:00 PKT) + `workflow_dispatch`; Python setup, pip cache, `playwright install --with-deps chromium`; secrets: DATABASE_URL, GEMINI_API_KEY, GEMINI_MODEL, SMTP_USER, SMTP_APP_PASSWORD, ALERT_TO_EMAIL; timeout 60 min.
- R3 Email digest (D-12): one per brand with new High results; never repeats (`alerts` unique key); the email uses the same safe wording + disclaimer.
- R4 Evaluation `scripts/evaluate.py` on the **frozen test set**: rules vs ML; accuracy, precision, recall, F1, FPR; confusion matrices (PNG); `not_enough_data` cases reported separately; error analysis of every wrong case.
- R5 User study: 10–15 users, Google Form (clarity, usefulness, trust 1–5; language preference; comments) → `results/user_study.csv` + summary.
- R6 Decide the displayed score (rules or ML) from the test results → DECISION_LOG.
- R7 *(Optional)* Chrome extension MV3, click-only (D-03): popup → current tab URL → `/api/check` → level + "See full result" link. Permissions: `activeTab` only.

## 3. Tasks
1. nightly_scan.py → run locally once for 2 brands.
2. The workflow file + secrets → manual run → check the logs → wait for one scheduled run.
3. `email_alert.py` → test with a fake High result to your own email.
4. evaluate.py → results + charts.
5. Run the user study (forms + WhatsApp to classmates); summarise.
6. Extension only if 1–5 are done.

## 4. Implementation approach
The nightly job reuses the orchestrator (`mode="nightly"`). The evaluation uses `mode="evaluation"` with snapshots for offline sites (marked as such).

## 5. Files
`scripts/nightly_scan.py`, `.github/workflows/nightly.yml`, `app/alerts/email_alert.py`, `scripts/evaluate.py`, `results/evaluation.csv`, `results/confusion_rules.png`, `results/confusion_ml.png`, `results/error_analysis.md`, `results/user_study.csv`, `extension/` (optional).

## 6. Dependencies
Phases 03–07; the GitHub repo; a Gmail App Password.

## 7. Expected output
One automatic nightly run in the Actions history, one alert email received, the evaluation tables + charts, the user-study summary.

## 8. Risks
- A scheduled run is delayed or skipped by GitHub → `workflow_dispatch` for demos; record it.
- The job is too long → limit to 50 new domains per brand per night.
- Test sites offline at evaluation time → evaluate from snapshots and state this clearly in the thesis.
- Few users reply → ask early in the week; 10 is the minimum.

## 9. Validation criteria
- ≥ 1 successful scheduled run + 1 manual run.
- The alert email arrives once, not twice, for the same site.
- `evaluation.csv` covers all 50 test sites for both methods.
- ≥ 10 user responses.

## 10. Testing requirements
Unit test for the alert de-duplication; a dry-run flag for the nightly scan; evaluation numbers checked by recomputing one confusion matrix by hand.

## 11. Definition of Done
All criteria pass; results in TESTING_REPORT; score decision recorded; docs and tracker updated.
