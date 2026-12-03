# PROJECT_ARCHITECTURE

**Last updated:** 24 Nov 2026 · Related decisions: D-02, D-03, D-09, D-10, D-13, D-14, D-15

## 1. System architecture
```
                     ┌───────────────────────── Render (free) ─────────────────────────┐
 Buyer browser ─────▶│ FastAPI app                                                     │
 (HTML pages)        │  ├─ Web routes (Jinja2 pages): /, /result/{id}, /brands, /review │
 Chrome extension ──▶│  ├─ JSON API: /api/check, /api/result/{id}, ...                  │
 (click only)        │  └─ Orchestrator ─▶ Domain Agent ─▶ Content Agent ─▶ Risk Judge  │
                     │                                     (rules only,     ─▶ Explainer│
                     │                                      no Playwright)              │
                     └───────────────┬─────────────────────────────────────┬────────────┘
                                     │ SQL (psycopg)                        │ HTTPS
                                     ▼                                      ▼
                             Neon PostgreSQL                         Gemini API (free)
                                     ▲
                                     │ SQL
 ┌──────────── GitHub Actions (nightly, 21:00 UTC = 02:00 PKT) ─────────────┐
 │ nightly_scan.py: for 10 brands → Discovery Agent (generator+DNS, dnstwist,│
 │ crt.sh, buyer reports) → new domains → Domain → Content (+Playwright) →   │
 │ Risk Judge → Explainer → save → email digest (Gmail SMTP) for new High    │
 └───────────────────────────────────────────────────────────────────────────┘
```

## 2. Components
| Component | File | Input | Output |
| --- | --- | --- | --- |
| Orchestrator | `app/orchestrator.py` | URL (+ mode: `buyer` / `nightly`) | `RiskResult` saved in DB |
| Discovery Agent | `app/agents/discovery.py` | Brand row | List of candidate domains with source |
| Domain Agent | `app/agents/domain_agent.py` | Domain | `DomainInfo` (created_on, age_days, registrar, owner_hidden, source) |
| Content Agent | `app/agents/content_agent.py` | URL | `PageSignals` (rule signals + LLM JSON + evidence) |
| Risk Judge | `app/agents/risk_judge.py` | DomainInfo + PageSignals + brand registry | score, level, per-check signals, method |
| Explainer | `app/agents/explainer.py` | Checks + score | reasons_en, reasons_ur (LLM or template) |
| Safe fetcher | `app/core/safe_fetch.py` | URL | Page HTML/text (SSRF-safe, size/time limits) |
| Web routes | `app/web/routes.py` + `app/templates/` | HTTP | HTML pages |
| API routes | `app/api/routes.py` | HTTP JSON | JSON |
| DB layer | `app/db/*.py` | — | SQL helpers |
| Alerts | `app/alerts/email_alert.py` | New High results | Email digest |
| ML training | `ml/train.py` | `data/features.csv` + labels | `ml/model.joblib`, metrics |

## 3. Data flow
**Buyer check (online, target < 60 s):**
1. User submits a URL → validate (http/https, length, not an IP literal) → normalise to the registered domain (tldextract).
2. Cache: if checked within 24 h → return the saved result.
3. Domain Agent (RDAP/WHOIS, timeout 10 s) → `unknown` on failure.
4. Content Agent: safe fetch (timeout 15 s, max 3 MB) → rule extractors → Gemini (1 call, cached) → `unknown` for LLM fields on failure.
5. Risk Judge: brand-match check against the registry, then rules score (v1); ML score (v2) also stored once it is trained.
6. Explainer → reasons in both languages (template fallback).
7. Save everything → render the result page (or return JSON).

**Nightly scan (GitHub Actions):**
1. For each brand: Discovery → de-duplicate → skip official domains → keep only **new or not checked in the last 7 days** domains.
2. Run steps 3–7 for each (Playwright fallback allowed).
3. For new results with level High → one email digest per brand → record in `alerts` (never alert twice).

## 4. Feature interactions
- A buyer's checked link is also stored in `buyer_reports`; if it matches a brand keyword, the next nightly scan includes it.
- The brand dashboard reads `domains` + the latest `risk_results` per domain.
- A review request is linked to a domain; the admin can mark it `reviewed`. The score is not changed automatically; the admin can add a note.
- The Chrome extension calls `/api/check` only when the user clicks, and shows the level + a link to the full result page.

## 5. Authentication and authorization
| Area | Access |
| --- | --- |
| Home, check, result pages, review-request form, `/api/check`, `/health` | Public |
| Brand dashboard, review-request queue, "run scan now" | Admin/demo login (one account: password hash in env, signed session cookie, logout) |
| Nightly job | Runs in GitHub Actions with secrets; no web login |

## 6. Security considerations
1. **SSRF** (D-13): resolve the domain → block private, loopback, link-local and reserved IPs; only ports 80/443; re-check the IP after each redirect; max 5 redirects.
2. **Resource limits:** timeouts on every network call, 3 MB page limit, no file downloads, no JavaScript execution except Playwright in the nightly job.
3. **Prompt injection** (D-14): page text is put inside clearly marked delimiters; the LLM returns only schema fields; evidence quotes must exist in the page text, otherwise they are dropped; LLM-based checks carry at most 20% of the total weight.
4. **XSS:** Jinja2 autoescape on; scraped text is never rendered as HTML.
5. **SQL injection:** only parameterised queries.
6. **Abuse / quota protection:** per-IP limit on `/api/check` (e.g. 10 checks per 10 minutes), 24 h cache.
7. **Secrets:** `.env` locally, Render env vars, GitHub Actions secrets; `.env` in `.gitignore`.
8. **Privacy:** no buyer personal data stored; no personal data sent to Gemini; extension is click-only (D-03).
9. **Legal wording:** never "fake/fraud/scam" in results; disclaimer on every result; no automatic reporting.

## 7. Scalability and performance (FYP level)
- Expected load is tiny (demo + 10–15 users). Caching and the nightly batch keep LLM calls low.
- Render cold start (~1 min) is accepted; `/health` is opened before demos.
- Discovery DNS checks run in the nightly job, not in web requests.

## 8. File and folder structure
```
trustmirror/
├── app/
│   ├── main.py                 # FastAPI app, middleware, route includes
│   ├── config.py               # reads .env, weights, thresholds
│   ├── orchestrator.py
│   ├── agents/
│   │   ├── discovery.py
│   │   ├── domain_agent.py
│   │   ├── content_agent.py
│   │   ├── extractors.py       # regex/rule extractors
│   │   ├── llm_client.py       # Gemini wrapper (schema, cache, fallback)
│   │   ├── risk_judge.py
│   │   └── explainer.py
│   ├── core/
│   │   ├── safe_fetch.py
│   │   ├── domain_utils.py     # normalise, tldextract
│   │   └── models.py           # pydantic data classes
│   ├── db/
│   │   ├── connection.py
│   │   ├── schema.sql
│   │   └── queries.py
│   ├── api/routes.py
│   ├── web/routes.py
│   ├── alerts/email_alert.py
│   ├── templates/              # base.html, index.html, result.html, brands.html, ...
│   └── static/                 # style.css, small JS
├── ml/
│   ├── build_features.py
│   ├── train.py
│   └── model.joblib
├── scripts/
│   ├── load_brands.py
│   ├── capture_site.py         # Week 1 snapshot tool (D-04)
│   ├── nightly_scan.py
│   ├── evaluate.py
│   └── trustmirror_laptop_test.py   # original test script (kept for reference)
├── tests/
├── data/
│   ├── brands.csv
│   ├── seed_links.csv          # suspicious links collected from Week 1
│   ├── labels.csv              # training labels
│   ├── test_set.csv            # frozen 50 sites
│   ├── features.csv
│   └── snapshots/              # NOT in Git
├── results/
├── extension/                  # optional
├── docs/
│   ├── planning/               # this folder
│   └── screenshots/
├── .github/workflows/nightly.yml
├── .env  .env.example  .gitignore  requirements.txt  README.md
├── DAILY_LOG.md  GUIDELINES.md  THESIS.md
```
