# TrustMirror: Working Guidelines

Rules for building the project safely, cleanly and on time. Read this once, then come back whenever you are unsure.

---

## 1. Golden rules
1. **One task at a time.** Finish it, test it, commit it, log it. Then move to the next one.
2. **Free tools only.** Never add a paid API or enter card details anywhere.
3. **Never say "fake" or "fraud"** in the app, emails or thesis results. Say "risk level" and show the evidence.
4. **Disclaimer on every result**, word for word:
   *"This is an automated risk estimate based on public signals, not a legal judgment. Verify before paying."*
   Roman Urdu: *"Yeh public signals par mabni automatic risk andaza hai, qanooni faisla nahi. Payment se pehle tasdeeq karein."*
5. **Unknown is not risky.** If data is missing, mark it `unknown`. Never guess.
6. **A human always decides.** Nothing is reported to NCCIA or a hosting company automatically.
7. **Secrets stay in `.env`.** Never paste keys into code, chats, screenshots or the thesis.

## 2. Daily routine (about 4–5 hours)
1. Open `DAILY_LOG.md` and read yesterday's "Next" line.
2. Open `docs/planning/PROGRESS_TRACKER.md`, then the current `PHASE_xx.md`, and find the next unfinished task.
3. Activate the venv: `cd D:\trustmirror` → `.\venv\Scripts\Activate.ps1`
4. Do the task and run its test.
5. Check the phase's validation criteria. A task is not done just because the code runs.
6. Commit: `git add .` → `git commit -m "P03-1: keyword generator"` → `git push`
7. Add today's entry to `DAILY_LOG.md` (5 lines are enough).
8. Update `PROGRESS_TRACKER.md` and, if you ran a test, `TESTING_REPORT.md`.
9. If something is useful for the thesis (a number, screenshot or table), note it under that chapter in `THESIS.md`.

## 3. How to ask for help (with Claude)
In a **new chat**, attach these files: `TrustMirror_Project_Context.md`, `docs/planning/MASTER_ROADMAP.md`, the current `PHASE_xx.md`, `PROGRESS_TRACKER.md` and `DAILY_LOG.md`. Then write:

```
Phase/Task: P03, task 4 (crt.sh)
What I did: ran python -m backend.agents.discovery
What happened: <paste the FULL error text>
What I expected: list of domains
```
Always paste the **full** error (all lines), not just the last line.

## 4. Git rules
- Commit after every task. Message format: `Task <number>: <short what>`.
- Never commit: `venv/`, `.env`, `data/snapshots/`, large files (over 10 MB).
- If you break something: `git status` shows what changed; `git checkout -- <file>` restores the last committed version of that file.
- Push at least once a day, so GitHub is your backup.

## 5. Code rules
- Comments and names in **English**. One agent = one file.
- Small functions that do one job, each with a 1-line docstring.
- **Every network call has a timeout** (requests: `timeout=15`).
- Wrap risky calls in `try/except`. Return `unknown` instead of crashing.
- Settings (model ID, weights, thresholds) live in `.env` or a `config.py`, not scattered in the code.
- Print or log what each agent is doing (e.g. `[Domain] pksapphire.online → age 208 days`), which helps both debugging and the viva.

## 5a. Folder rule: nothing is mixed (D-34)
Every kind of file has exactly one home. Never put a file in another folder's home.

| Folder | Only this goes here | Never here |
| --- | --- | --- |
| `backend/` | Python code of the app: API, orchestrator, agents, scoring, fetch, db, integrations | HTML, CSS, JavaScript, images, data files |
| `frontend/` | Everything the user sees: `templates/` (HTML), `static/css/`, `static/js/`, `static/icons/`, PWA `manifest.json`, `service-worker.js` | Python code, data files |
| `data/` | Input data only: CSV/JSON (brands, seed links, labels); `data/snapshots/` (not in git) | Code of any kind |
| `scripts/` | Python scripts you run by hand (capture, labelling helpers, evaluation) | App code that the API imports |
| `tests/` | pytest tests only | App code |
| `models/` | Trained model files (`.joblib`) | Code, data CSVs |
| `results/` | Numbers and charts for the thesis (CSV, PNG) | Code, input data |
| `docs/` | Documentation and screenshots | Code |

How the two sides talk: the **backend** sends data (JSON, or values for a template); the **frontend** decides how it looks. Backend Python never contains HTML strings, and frontend files never contain scoring or checking logic.

`tests/test_structure.py` checks this rule automatically. If it fails, move the file to its correct folder.

## 6. Safe and legal scanning
- Only **read** pages. Never log in, fill forms, add to cart, pay, or download files from a checked site.
- Use polite speeds: crt.sh one query per brand per night; DNS checks with a timeout; at most 1 page request per second per site.
- Scam sites can be harmful: open them only through the code, and avoid opening them in your normal browser.
- Do not store buyers' personal data. Review requests store only what the shop owner types.
- Do not send personal data to Gemini. On the free tier, Google may use prompts to improve its products.
- The brand dashboard is a **demo**. Do not email real brands from the system.

## 7. Free-tier rules
| Service | Limit to remember | Habit |
| --- | --- | --- |
| Gemini | Per-project daily quota, resets at 1 PM Pakistan time; model names change | Cache, one call per site, model ID in `.env`, template fallback |
| Neon | 1 GB storage, 100 CU-hours/month | Store text and signals, not images or full HTML |
| Render | Sleeps after 15 min; loses local files | Open `/health` before a demo; all data in Neon |
| crt.sh | About 5 requests/min, often slow | 15 s gap, retries, skip on failure |
| GitHub Actions | Cron in UTC; 60-day inactivity rule (public repos) | Keep committing; `workflow_dispatch` for manual runs |
| Gmail SMTP | Needs an App Password (2-step verification on) | Use a separate project Gmail account |

## 8. Data and labelling rules
- **Label 1 (high-risk):** listed as risky on ScamAdviser/MalwareTips, or clear evidence (brand copy + new domain + advance payment only). Save the evidence link.
- **Label 0 (genuine):** official brand sites and long-running, well-known Pakistani stores.
- If you are not sure, **leave it out**. Wrong labels damage the model.
- The **test set (50 sites) is frozen** in Week 4 and never used for training. In the viva, this proves the results are fair.
- Write the date you checked each site, because sites change.

## 9. Testing rules
- Each agent gets at least one small test in `tests/`.
- Always test with **one official site and one suspicious site** before running on many.
- Report results honestly, including mistakes (false positives). Examiners trust honest numbers.

## 10. Thesis habits
- Take a screenshot of every working feature the same day (`docs/screenshots/`).
- Save every number that goes in the thesis to `results/` as a CSV.
- Write one paragraph per week in `THESIS.md`. Don't leave it all for Week 8.

## 11. Viva practice questions
1. What is the problem, and why can't antivirus solve it?
2. Why multi-agent? What does each agent do?
3. How does discovery work? Why did dnstwist miss the 3 domains? (They were brand + word + new TLD, not spelling mistakes.)
4. What are the 9 checks, and how is the score calculated? What happens with unknown data?
5. Why both rules and ML? Which was better, and why?
6. How did you avoid data leakage? (Frozen test set.)
7. What are precision, recall and false-positive rate? Why does a false positive matter here? (It harms a genuine shop.)
8. What are your legal and ethical safeguards?
9. What are the limitations? (Cannot inspect real goods, .pk WHOIS limits, small dataset, free-tier limits.)
10. What is the future work?

Key lines:
- *"Link check sirf interface hai; asal kaam yeh hai ke system khud naqli sites dhoondta hai, 4 AI agents se jaanch karta hai, ML se score deta hai, aur roz automatic chalta hai."*
- *"Mera system ilzaam nahi lagata; saboot ke saath risk batata hai, aur faisla insaan karta hai."*
