# PHASE 05: Explanations & Dataset
**Week 4 · 16–22 Dec 2026 · Status: NOT STARTED · Depends on: Phase 04**

## 1. Objective
Clear explanations in two languages, plus a labelled dataset: a frozen test set and a training set.

## 2. Requirements
- R1 Explainer: input = 9 checks (+ score later); output = 3–6 short reasons in English and Roman Urdu, mentioning evidence. It never uses "fake", "fraud" or "scam" (checked by code: forbidden words are replaced by the template).
- R2 Template fallback: one sentence per check status, in both languages, filled with the evidence (e.g. `"This domain is only {months} months old." / "Yeh domain sirf {months} mahine purana hai."`).
- R3 **Test set frozen first** (D-06): `data/test_set.csv`, 50 sites (25 genuine, 25 high-risk), with evidence links, checked dates and snapshots. Committed to Git before any training.
- R4 Training set: `data/labels.csv`, about 100 sites (~50/50). **No overlap with the test set** (checked by code).
- R5 Label rules (`GUIDELINES.md` §8). At least 30% of the high-risk labels set by hand from evidence, not only from ScamAdviser/MalwareTips (to reduce circularity).
- R6 `ml/build_features.py` → `data/features.csv` (one row per site: 9 signals with unknown flags, age_days, max_discount_pct, label).

## 3. Tasks
1. `app/agents/explainer.py` (LLM prompt + forbidden-word check + template fallback).
2. `app/agents/templates_text.py` (EN/UR sentences).
3. Choose and freeze the 50 test sites → commit with the message "Freeze test set".
4. Collect and label ~100 training sites (seed_links + discovery + reports + genuine stores).
5. Run the agents on all of them (use snapshots for offline sites) → `build_features.py`.
6. Check the class balance and the unknown rates per feature; write them in `TESTING_REPORT.md`.

## 4. Implementation approach
Collection is spread over the week (about 25 sites a day). Genuine sites: the 10 brand sites + well-known Pakistani stores with long domain history. High-risk: reports + evidence-based discoveries.

## 5. Files
`app/agents/explainer.py`, `app/agents/templates_text.py`, `data/test_set.csv`, `data/labels.csv`, `ml/build_features.py`, `data/features.csv`, `tests/test_explainer.py`, `tests/test_dataset.py`.

## 6. Dependencies
Phase 04 (agents give the features); seed links collected since Phase 02.

## 7. Expected output
Explanations that read well in both languages; 150 labelled sites (100 train + 50 test) with features.

## 8. Risks
- **Not enough live high-risk sites (biggest project risk)** → use the snapshots from Week 1 onwards; if still short, reduce the test set to 40 (20/20) and record it in DECISION_LOG.
- Label mistakes → leave out uncertain sites.
- The LLM writes Roman Urdu inconsistently → the template is used for the UR text if needed.

## 9. Validation criteria
- A key/limit failure still gives a complete explanation (template).
- No forbidden word in 20 generated explanations.
- `test_dataset.py`: no URL is in both files; test set = 50 with a 25/25 split; training ≥ 90 rows.
- The test-set commit date is earlier than any training code commit.

## 10. Testing requirements
Unit tests for the explainer (forbidden words, fallback) and the dataset checks; a manual read of 10 explanations, noted in TESTING_REPORT.

## 11. Definition of Done
All criteria pass; datasets committed (no snapshots); docs, tracker and log updated.
