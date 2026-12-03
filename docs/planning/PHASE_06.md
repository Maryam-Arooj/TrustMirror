# PHASE 06: Risk Judge, Orchestrator & API (Mid Demo)
**Week 5 · 23–29 Dec 2026 · Status: NOT STARTED · Depends on: Phase 05**

## 1. Objective
A working end-to-end check through a JSON API, with rule scoring and a trained ML model, ready for the mid demo.

## 2. Requirements
- R1 Rules v1: weights from `MASTER_ROADMAP.md` (domain age 20, owner 10, brand name 20, contact 10, payment 15, price 10, return policy 5, reviews 5, social links 5); `Risk = 100 × Σ(w·s) ÷ Σw` over known checks only; < 4 known → `not_enough_data` (D-07). LLM-only signals ≤ 20% of the weight (D-14).
- R2 Brand-match logic: the domain contains a brand keyword, or the LLM says it claims a brand, **and** it is not an official domain → brand-name signal 1 + the official site shown.
- R3 ML v2 (D-05): logistic regression (main) + Random Forest, stratified 5-fold CV on the training set only; metrics: accuracy, precision, recall, F1, FPR; LR coefficients reported as "learned weights"; model saved with joblib.
- R4 Orchestrator `run_check(url, mode)` with a 24 h cache; saves to `risk_results`. The shown score = rules until the ML model is validated on the test set in Phase 08 (then decide; record in DECISION_LOG).
- R5 FastAPI JSON endpoints from `API_SPECIFICATION.md` §1 (+ rate limit on `/api/check`).
- R6 Mid-demo package: a 5-minute script + 4 slides.

## 3. Tasks
1. `app/agents/risk_judge.py` (rules + brand match) + tests: pksapphire-like signals → High (~88); official → Low (0); 3 known checks → not_enough_data.
2. `ml/train.py` → `results/ml_cv.csv`, `results/lr_weights.csv`, `ml/model.joblib`.
3. `app/orchestrator.py` + `app/db/queries.py` (save/load results, cache).
4. `app/api/routes.py` + a simple in-memory per-IP rate limiter.
5. Swagger test with 5 URLs; save the JSON examples to `docs/`.
6. Mid demo to the supervisor; write his feedback in DECISION_LOG and the daily log.

## 4. Implementation approach
Rules are a pure function (easy to test). ML features are built by the same code that builds `features.csv` (one function, no mismatch).

## 5. Files
`app/agents/risk_judge.py`, `app/orchestrator.py`, `app/db/queries.py`, `app/api/routes.py`, `app/main.py`, `ml/train.py`, `ml/model.joblib`, `results/ml_cv.csv`, `results/lr_weights.csv`, `tests/test_risk_judge.py`, `tests/test_api.py`.

## 6. Dependencies
Phases 04–05; scikit-learn, pandas, joblib, matplotlib.

## 7. Expected output
`POST /api/check` returns a full `CheckResult` in < 60 s for a new site and < 1 s from the cache.

## 8. Risks
- The ML model overfits or performs worse than the rules → that is a valid finding; report it honestly. The rules stay as the shown score.
- Many unknowns for .pk sites → `not_enough_data` too often → review the threshold with real data (record any change).
- The rate limiter resets when Render restarts → acceptable for an FYP (note in KNOWN_ISSUES).

## 9. Validation criteria
- The 3 risk-judge tests pass.
- CV metrics saved; the LR weights file exists.
- API tests: valid URL → 200 with all fields; `http://127.0.0.1` → 400; 11th call in 10 min → 429; second call → `cached: true`.

## 10. Testing requirements
pytest (unit + API with TestClient and mocked network); a manual Swagger run on 5 sites recorded in TESTING_REPORT.

## 11. Definition of Done
All criteria pass; mid demo done and feedback recorded; docs and tracker updated.
