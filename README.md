# TrustMirror

AI multi-agent system that checks a Pakistani online shop link and gives a 0-100 risk score with evidence in English and Roman Urdu. FYP, BS CS, GCUF Sub Campus Samundri.

**Status:** P01 complete; frontend demo built (13 Dec 2026, D-35). Agents are stubs/demo data; `backend/scoring/rules.py` is real.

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
Then open http://127.0.0.1:8000/ (website), http://127.0.0.1:8000/docs (API) and http://127.0.0.1:8000/health.

**On your phone (same Wi-Fi):** run `uvicorn backend.main:app --host 0.0.0.0 --port 8000`, find the laptop's IP with `ipconfig` (IPv4 Address, e.g. 192.168.1.5) and open `http://192.168.1.5:8000` on the phone. Allow Python through the Windows firewall if asked.

**Demo mode (D-35):** agents are not connected yet, so a few example links use demo agent data from `data/demo/` (every such result shows a "Demo data" badge). Scores are always calculated by the real `rules.py`. Brand dashboard and impersonating domains: log in at `/login` with any email and password.

**Pages:** `/` scan · `/report/<scan id>` security report · `/history` · `/dashboard` · `/domains` · `/about` · `/review` · `/docs` (API).

## Layout
- `backend/main.py` API (`/health`, `/api/check`)
- `backend/orchestrator.py` runs the agents, always returns one of 6 states
- `backend/agents/` discovery, domain, content, explainer
- `backend/scoring/rules.py` scoring v1.1 · `ml.py` LR + RF (P06)
- `backend/fetch/`, `backend/db/`, `backend/integrations/` filled from January
- `frontend/` HTML templates, CSS, JS, PWA files (P07); no Python
- `data/` brands, known genuine shops, seed links, labels; no code
- `tests/` pytest (`test_structure.py` enforces the folder rule)

**Folder rule (D-34):** backend, frontend, data, scripts, tests, models, results and docs never mix. See GUIDELINES.md §5a.

Planning: MASTER_ROADMAP, RESULT_RULES, DECISIONS and PHASE files (Claude project) and `docs/planning/`.
