# TECH_STACK

All free. Versions are pinned in Phase 1 with `pip freeze > requirements.txt` after a working install.

## 1. Stack
| Layer | Choice | Why | Free-tier notes (checked 24 Nov 2026) |
| --- | --- | --- | --- |
| Language | Python 3.11 or 3.12 | Already installed; all libraries support it | Check with `python --version` in Phase 1 |
| Web framework | FastAPI + Uvicorn | Fast, auto API docs (`/docs`), async-friendly | — |
| Pages (UI) | Jinja2 templates + small CSS (Pico.css or plain) + a little vanilla JS | One codebase (D-02) | — |
| Forms | python-multipart | Needed by FastAPI for HTML forms | — |
| Sessions | Starlette `SessionMiddleware` (itsdangerous) | Signed cookie for the admin/demo login | — |
| Database | Neon PostgreSQL + psycopg 3 (plain SQL) | Free, persistent, cloud (D-09) | 1 GB storage/project, 100 CU-hours/month, sleeps after 5 min idle |
| Config | python-dotenv | Secrets in `.env` | — |
| Domain parsing | tldextract | Correctly splits `shop.example.com.pk` | Bundled suffix list |
| DNS | dnspython | Fast DNS checks for discovery | — |
| Lookalikes | dnstwist (Python API) | Spelling-variation discovery | — |
| CT logs | crt.sh JSON via requests | New HTTPS sites with the brand name | ~5 req/min per IP, unofficial JSON, often slow |
| WHOIS/RDAP | requests → `rdap.org`; python-whois fallback | Domain age, registrar, privacy | .pk: no RDAP; WHOIS `whois.pknic.net.pk` |
| Page download | requests + BeautifulSoup4 (lxml parser) | Fast, light | — |
| JS pages | Playwright (Chromium) | Only for the nightly job and the laptop (D-10) | Too heavy for Render free |
| LLM | Gemini API via `google-genai` SDK + pydantic schemas | Free tier, structured JSON output | Per-project daily quota, resets midnight Pacific (1 PM PKT); model IDs change; free-tier prompts may be used by Google |
| ML | scikit-learn, pandas, joblib | LR + RF (D-05) | — |
| Charts (thesis) | matplotlib | Confusion matrices, bar charts | — |
| Tests | pytest | Simple tests per agent | — |
| Email | Python `smtplib` + Gmail App Password | Free (D-12) | Needs 2-step verification on Gmail |
| Automation | GitHub Actions | Nightly cron | Cron in UTC; public repos: scheduled jobs disabled after 60 days without activity; private repos: monthly free minutes |
| Hosting | Render free web service | Hosts API + pages | Sleeps after 15 min; ~1 min wake; files lost on restart |
| Extension (optional) | Chrome Manifest V3, vanilla JS | Click-to-check (D-03) | — |

**Removed from the proposal:** Next.js, Vercel (D-02). Node.js is not needed for the main app.

## 2. Third-party services and accounts needed
| Service | Account needed | Secret |
| --- | --- | --- |
| GitHub | Yes | — (Actions secrets inside GitHub) |
| Neon | Yes | `DATABASE_URL` |
| Google AI Studio | Yes | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Gmail (separate project account recommended) | Yes | `SMTP_USER`, `SMTP_APP_PASSWORD` |
| Render | Yes | Same env vars as `.env` |

## 3. `.env` template (`.env.example` is committed, `.env` is not)
```
DATABASE_URL=
GEMINI_API_KEY=
GEMINI_MODEL=
SMTP_USER=
SMTP_APP_PASSWORD=
ALERT_TO_EMAIL=
ADMIN_PASSWORD_HASH=
SESSION_SECRET=
APP_ENV=local
```
