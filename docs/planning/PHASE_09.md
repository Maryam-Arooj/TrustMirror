# PHASE 09: Deployment, Thesis & Final Demo
**Week 8 · 13–19 Jan 2027 (+ buffer to 31 Jan) · Status: NOT STARTED · Depends on: Phase 08**

## 1. Objective
The system is live on the internet, the thesis is complete, and the final demo is ready with a backup.

## 2. Requirements
- R1 Render web service: build `pip install -r requirements.txt`; start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`; env vars set; `APP_ENV=production` (Playwright off); health check path `/health`.
- R2 Live end-to-end test: buyer check, result, review request, admin login, brand pages; the extension pointed at the live URL (if built).
- R3 Thesis: all chapters filled from `THESIS.md`, abstract with real numbers, figures/tables numbered, references verified, department format → PDF.
- R4 Final slides (PowerPoint) + a 3–5 minute recorded demo video (backup).
- R5 `README.md` final: what it is, how to run locally, env vars, how to run the tests, live link.
- R6 Viva practice with the questions in `GUIDELINES.md` §11.

## 3. Tasks
1. Deploy to Render → fix any build errors → test live.
2. Update the nightly job if needed (same DB, so no change expected).
3. Write thesis Chapters 4–6 + abstract (Chapters 1–3 already drafted).
4. Slides + demo video.
5. Final readme + tag the release `v1.0` in Git.
6. Two practice vivas (a friend asks questions).

## 4. Implementation approach
Deploy early in the week (day 1), so problems leave time; thesis writing on days 2–6.

## 5. Files
`render.yaml` (optional), `README.md`, `THESIS.md` → thesis PDF, slides `.pptx`, `docs/demo.mp4` (not in Git if large).

## 6. Dependencies
All earlier phases.

## 7. Expected output
A live URL, the thesis PDF, slides, a demo video, the repo tagged v1.0.

## 8. Risks
- Render build fails (lxml/psycopg wheels) → pin the Python version (`PYTHON_VERSION` env var) to the one used locally.
- A cold start during the demo → open `/health` 2 minutes before; the video as backup.
- Thesis time pressure → Chapters 1–3 already drafted; numbers already in `results/`.

## 9. Validation criteria
- The live URL works from a phone on mobile data.
- Every number in the thesis matches a file in `results/`.
- The demo video covers: buyer check (High and Low examples), the brand dashboard, the nightly run history, the evaluation results.

## 10. Testing requirements
A live smoke test checklist (10 items) in TESTING_REPORT, run on the demo day morning.

## 11. Definition of Done
Everything submitted; tracker shows all phases COMPLETE (or the optional extension marked SKIPPED with the reason).
