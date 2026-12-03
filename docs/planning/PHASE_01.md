# PHASE 01: Setup & Development Environment
**Week 1 · 25–26 Nov 2026 · Status: NOT STARTED · Depends on: approval of the plan**

## 1. Objective
A clean, reproducible project base on the laptop and on GitHub.

## 2. Requirements
- R1 Python 3.11+ confirmed.
- R2 Folder structure as in `PROJECT_ARCHITECTURE.md` §8.
- R3 Virtual environment (`venv`) and `requirements.txt`.
- R4 `.gitignore`, `.env.example`, `README.md` (how to run).
- R5 Git repo pushed to GitHub (private for now).
- R6 Existing files placed: `brands.csv` → `data/`, `trustmirror_laptop_test.py` → `scripts/`, proposal + slides → `docs/`.

## 3. Tasks
1. Check `python --version`, `git --version`.
2. Create the folders (`app/agents`, `app/core`, `app/db`, `app/api`, `app/web`, `app/alerts`, `app/templates`, `app/static`, `ml`, `scripts`, `tests`, `data/snapshots`, `results`, `docs/screenshots`) with empty `__init__.py` in the Python packages.
3. `python -m venv venv` → activate (fix the PowerShell execution policy if needed).
4. Write `requirements.txt` (first set): fastapi, uvicorn[standard], jinja2, python-multipart, itsdangerous, psycopg[binary], python-dotenv, requests, beautifulsoup4, lxml, tldextract, dnspython, python-whois, google-genai, pydantic, pytest. Install.
5. Write `.gitignore` (venv/, __pycache__/, .env, data/snapshots/, *.pyc, results/tmp/).
6. Write `.env.example` (`TECH_STACK.md` §3) and a short `README.md`.
7. Write `app/main.py` with only `/health` returning `{"status":"ok"}` → run `uvicorn app.main:app --reload` → open `http://127.0.0.1:8000/health` and `/docs`.
8. `pip freeze > requirements.txt` (pins versions).
9. `git init` → first commit → create the GitHub repo → push.

## 4. Implementation approach
Small steps, each run and checked before the next. Windows PowerShell commands.

## 5. Files and folders
`requirements.txt`, `.gitignore`, `.env.example`, `README.md`, `app/main.py`, all folders above.

## 6. Dependencies
Python, Git, a GitHub account, internet.

## 7. Expected output
The project runs locally (`/health` OK), and the code is on GitHub.

## 8. Risks
- PowerShell blocks venv activation → `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- `psycopg[binary]` or `lxml` install fails on a very new Python → use Python 3.12.
- `.env` committed by mistake → check `git status` before every commit.

## 9. Validation criteria
- `python -c "import fastapi, jinja2, psycopg, requests, bs4, tldextract, dns.resolver, whois, google.genai"` → no error.
- `/health` returns `{"status":"ok"}`; `/docs` opens.
- GitHub shows the files; `.env` and `venv/` are **not** there.

## 10. Testing requirements
`tests/test_health.py` using FastAPI `TestClient` → `pytest` passes.

## 11. Definition of Done
All validation criteria pass, pytest is green, the commit is pushed, `PROGRESS_TRACKER.md` and `DAILY_LOG.md` are updated.
