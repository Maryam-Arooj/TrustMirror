# TrustMirror: Daily Log

A short record of what was done each day. Newest entry at the top.

**Format (copy for each day):**
```
## <Date> · Week <n> · Task <number>
- Done:
- Files changed:
- Problems / fixes:
- Result / numbers:
- Next:
```

---

## Sun 13 Dec 2026 (afternoon) · P07 · Professional dark redesign (D-37)
- **Done:** Rebuilt the website as a dark "security analyst" app (references: PhiShark, Cypho, SOCRadar): sidebar app shell, Scan page, Security Report (scan ID, gauge, threat bar, risk indicators, passed checks, confidence, 7 tabs, Export PDF), Scan history, Brand dashboard (KPIs, donut + bar charts from the 37 real seed links), Impersonating domains (filters + detail panel).
- **New real code:** `backend/lexical.py` brand similarity rate + name factors (e.g. junaidjamshd.com 96% to J. Junaid Jamshed, typo); `backend/history.py` scan IDs. 82 tests pass. Checked at 375 px and 1366 px: no side scroll, no console errors.
- **Next:** Maryam reviews on laptop + phone; commit; practise the demo.

## Sun 13 Dec 2026 · P07 (frontend first, D-35) · Demo website
- **Done:** Full website built in design option 2 ("Bold verdict", Ink and Paper colours): home, result page (all 6 states), about, review form, demo login, brand dashboard (real 37 seed links), PWA manifest + service worker + Android share target. EN / Roman Urdu toggle. Fonts and icons self-hosted (works offline). Checked at 375 px and 1280 px: no horizontal scroll, no console errors. 66 tests pass.
- **Decisions:** D-36 demo moved to Tue 15 Dec. Lovable design rejected (wrong labels: "Not enough data" on a scored result, "Verified official" badge on a copy site).
- **Demo data:** `data/demo/agent_outputs.json` gives agent outputs for 6 example sites; scores come from the real formula (87, 100, 13).
- **Next:** Maryam checks the site on laptop and phone, lists changes; commit; practise the demo flow for Tuesday.

## Thu 3 Dec 2026 · P01 · Skeleton + scoring rules
- **Done:** Full `backend/` skeleton (API, orchestrator, 4 agent stubs, fetch, DB schema, integration stubs). Real `scoring/rules.py` (v1.1, N/A + Unknown, half-up rounding). `/health` and `/api/check` run. 31 pytest tests pass. `brands.csv` with 10 clothing brands; all official domains verified online.
- **Decisions:** D-28 brand list (clothing only), D-29 official domains incl. mariab.ae, nishatlinenuk.com, ideas.com.pk, D-30 one disclaimer everywhere, D-31 `backend/` folder + rounding.
- **Files:** backend/**, tests/**, data/brands.csv, data/known_genuine.csv, requirements.txt, .env.example, .gitignore, README.md, pytest.ini; GUIDELINES.md + API_SPECIFICATION.md disclaimer updated.
- **Thesis:** Ch 3.2 brand list, Ch 3.6 rounding rule, Ch 4.1 setup.
- **Next:** create venv on Windows, run `python -m pytest`, `git init` + first commit + private GitHub repo; keep adding links to seed_links.csv (7/30).

## Wed 25 Nov 2026 · Evidence added (fake rider / COD scam)
- **Done:** Maryam found an Instagram story from a genuine brand warning about a scammer who pretends to be a rider on WhatsApp and asks for the COD amount in advance.
- **Analysis:** this is a real Pakistani scam pattern, but **not a fake website**, so it is outside the system's detection scope.
- **Files changed:** `THESIS.md` (new section 1.3a as motivating evidence + future-work item), `PHASE_07.md` (R7a: COD safety tip on the result page).
- **Note:** the scammer's phone number is deliberately not stored in project documents (privacy/legal safeguard); the screenshot stays only in Maryam's own evidence folder.
- **Next:** approve the plan → Phase 01.

---

## Tue 24 Nov 2026 (night) · Data collection started (continuous track)
- **Done:** Searched public reports (ScamAdviser, MalwareTips, Trustpilot, news) for copy sites of the 10 brands. Created `data/seed_links.csv` with **7 candidate domains** (Sapphire 3, Khaadi 1, J. Junaid Jamshed 3). None opened; live status unknown.
- **Findings:**
  - Most reports are 1–2 years old, so many sites may be offline → capture the live ones first in P02 (K-17).
  - ScamAdviser is not reliable as a label: it flags an official Sapphire subdomain as unsafe but rates `junaidjamshedofficials.com` as safe (K-05). This supports TrustMirror's brand-registry approach (good thesis point).
  - Trustpilot "scam" reviews on real brand sites are customer-service complaints, not evidence of copy sites.
  - J. Junaid Jamshed official domain confirmed (`junaidjamshed.com`); only Bonanza Satrangi remains unverified.
  - Global context for the thesis: CTM360 FraudWear report (30,000+ fake fashion domains, 350+ brands) and Malwarebytes (20,000+ domain network).
- **Files changed:** `data/seed_links.csv` (new), `PHASE_02.md`, `KNOWN_ISSUES.md` (K-01, K-05 updated; K-17 added), `PROGRESS_TRACKER.md`, `THESIS.md` (1.1 context + references 9–11).
- **Next:** approve the plan → P01; in P02, capture the still-live seed sites first.

---

## Tue 24 Nov 2026 (late evening) · Planning stage · Duplicate check + extra research
- **Done:**
  - Deleted `PLAN.md` (it duplicated `docs/planning/MASTER_ROADMAP.md`). Each topic now has one file only.
  - Desk-checked the 8 unverified brand domains: 6 confirmed by public sources; J. Junaid Jamshed and Bonanza Satrangi still uncertain. Found official regional sites (.ae, UK, USA) that must go into the registry.
  - Checked the "ELFW-2031" dataset named in the proposal: **not found**. Found 2 real datasets and 3 relevant research papers instead.
- **Files changed:** `PHASE_02.md` (brand pre-check table), `KNOWN_ISSUES.md` (K-01 updated; K-15, K-16 added), `THESIS.md` (candidate sources in 2.3 and References), `DECISION_LOG.md` and `MASTER_ROADMAP.md` (PLAN.md deletion noted).
- **Next:** Maryam approves the plan → Phase 01 (setup).

---

## Tue 24 Nov 2026 (evening) · Planning stage · Architect review
- **Done:**
  - Did a critical review of the whole project (role-prompt). No code written.
  - Asked 4 questions. Answers: FastAPI + HTML (no Next.js); deadline end of Jan 2027; Chrome extension click-only; supervisor feedback not received yet.
  - Created the full planning set in `docs/planning/` (19 files).
  - Readiness decision: **READY WITH CONDITIONS** (start Phase 01 after approval).
- **Files changed:**
  - New in `docs/planning/`: PROJECT_OVERVIEW, PROJECT_ARCHITECTURE, TECH_STACK, DATABASE_DESIGN, API_SPECIFICATION, MASTER_ROADMAP, PHASE_01 … PHASE_09, PROGRESS_TRACKER, TESTING_REPORT, DECISION_LOG, KNOWN_ISSUES, CODING_READINESS_REPORT.
  - `PLAN.md`: replaced by a short pointer to `docs/planning/MASTER_ROADMAP.md`.
  - `GUIDELINES.md`: daily routine now uses the phase files and tracker; Vercel row removed; new commit-message format (`P03-1: ...`).
  - `THESIS.md`: tools list updated (FastAPI + Jinja2 instead of Next.js/Vercel); security safeguards added to 3.11.
- **Main changes from the earlier plan:**
  - Frontend: Next.js + Vercel → FastAPI + Jinja2 HTML (one codebase, one deploy). *Supervisor to confirm.*
  - Chrome extension: automatic → click-only (privacy). *Supervisor to confirm.*
  - Scam-site capture starts in Week 1 (not Week 4), because sites go offline.
  - ML: logistic regression learns the check weights (main), Random Forest for comparison.
  - Security added: SSRF protection, prompt-injection checks on LLM output, XSS escaping, rate limit.
  - Code folder renamed `backend/` → `app/`. **The earlier Task 1.1 instructions are replaced by `PHASE_01.md`.**
- **Language check:** all files reviewed; the viva key lines in `GUIDELINES.md` were translated to English. Roman Urdu is kept only as app output examples (disclaimer, explanation templates), clearly labelled. Recorded as D-17.
- **Next:** Maryam approves the plan → Phase 01 (setup).

---

## Tue 24 Nov 2026 · Week 0 · Planning
- **Done:**
  - Read the project context file and the final proposal (8 pages). Scope kept exactly the same.
  - Researched the free tools: Gemini free tier, Neon, Render, Vercel, crt.sh, .pk WHOIS, dnstwist, GitHub Actions, email options.
  - Created 4 project files in `D:\trustmirror`.
  - Wrote the instructions for Task 1.1 (project setup). Not run yet.
- **Files changed:**
  - `PLAN.md` (new): full 8-week plan with daily tasks, DB design, scoring weights, API list, risks.
  - `GUIDELINES.md` (new): working rules, safety and legal rules, free-tier rules, viva questions.
  - `DAILY_LOG.md` (new): this file.
  - `THESIS.md` (new): thesis outline, with Chapters 1–3 drafted from the proposal.
- **Research findings that affect the build:**
  - Gemini model names change and old models get shut down → keep the model ID in `.env`.
  - Gemini free-tier prompts may be used by Google → never send personal data.
  - IANA lists no RDAP server for .pk → use `whois.pknic.net.pk` and mark missing data as `unknown`.
  - crt.sh allows about 5 requests/min → 1 query per brand per night with retries.
  - Render free has little memory and sleeps → no Playwright on the server; run it in the nightly job.
  - Render's free Postgres expires after 30 days → confirms the choice of Neon.
  - GitHub cron uses UTC → nightly job at 21:00 UTC = 2:00 AM Pakistan time.
  - Email: Gmail SMTP + App Password (free, no domain needed).
- **Small additions (do not change the scope):** a `reference_price_pkr` column for the price check; a "Not enough data" result if fewer than 4 checks are known; a frozen 50-site test set kept apart from the ~100 training sites.
- **Next:** Task 1.1, project setup (folders, venv, requirements, Git, GitHub).

## 13 Dec 2026 (evening) — D-39 Similarity Engine + Network graph
- New: `/similarity` (hybrid pipeline: URL + Visual pHash + Structure Jaccard + Content TF-IDF → own impersonation score), report **Similarity** tab, 5th agent (Similarity Agent) on home and live monitor.
- New: `/network` (login): infrastructure graph of 37 domains, campaigns via union-find (shared hosting + registrar + name server), force-directed layout.
- Evasion test table (research plan, Phase 8) on the similarity page.
- Real code: backend/similarity.py, backend/network.py. Demo values labelled: data/demo/similarity.json, hosting/registrar.
- Tests: 103 passed. Ask supervisor on 15 Dec to approve D-39 as the main contribution (RQ6).
- Later: demo screenshots added (invented look-alike storefronts, no real logos/photos) via scripts/make_demo_shots.py. Similarity page now shows real-looking screenshots side by side with risk evidence boxes, logo-area crops and a pixel difference heatmap; pHash/Hamming now computed for real from these images. Report Screenshot tab and scan thumbnails added. Tests: 106 passed.
