# TrustMirror

AI multi-agent system that checks a Pakistani online shop link and gives a 0-100 risk score with evidence in English and Roman Urdu. FYP, BS CS, GCUF Sub Campus Samundri.

**Status:** P01 skeleton (December 2026). Agents are stubs; `backend/scoring/rules.py` is real.

## Run (Windows, PowerShell)
```
cd D:\trustmirror
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m pytest
uvicorn backend.main:app --reload
```
Then open http://127.0.0.1:8000/health and http://127.0.0.1:8000/docs.

## Layout
- `backend/main.py` API (`/health`, `/api/check`)
- `backend/orchestrator.py` runs the agents, always returns one of 6 states
- `backend/agents/` discovery, domain, content, explainer
- `backend/scoring/rules.py` scoring v1.1 · `ml.py` LR + RF (P06)
- `backend/fetch/`, `backend/db/`, `backend/integrations/` filled from January
- `data/` brands, known genuine shops, seed links, labels
- `tests/` pytest

Planning: MASTER_ROADMAP, RESULT_RULES, DECISIONS and PHASE files (Claude project) and `docs/planning/`.
