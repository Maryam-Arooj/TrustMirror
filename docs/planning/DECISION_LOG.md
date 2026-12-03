# DECISION_LOG

Every important decision, why it was made, and who approved it. Newest at the bottom.
Status: **Approved** (by Maryam) · **Proposed** (waiting) · **Supervisor to confirm** (changes something in the approved proposal).

| ID | Date | Decision | Reason | Alternatives considered | Status |
| --- | --- | --- | --- | --- | --- |
| D-01 | 24 Nov 2026 | Keep the scope of the approved proposal (2 users, 9 checks, 4 agents, 10 brands, free tools) | The proposal is final | — | Approved |
| D-02 | 24 Nov 2026 | **Frontend = FastAPI + Jinja2 HTML templates** (not Next.js). One codebase, one deploy on Render; Vercel no longer needed | Solo developer, 8 weeks: saves about 1 week and removes a second language/framework; easier to explain in the viva | Next.js on Vercel (more modern, but 2 codebases, CORS, 2 deploys); Streamlit (fast, but looks like a prototype, weak for dashboards and forms) | Approved · **Supervisor to confirm** |
| D-03 | 24 Nov 2026 | **Chrome extension checks only when the user clicks** the button (proposal said "warns automatically") | Automatic checking would send every visited URL to our server (browsing history) = privacy risk; also simpler | Automatic check with a privacy notice; no extension | Approved · **Supervisor to confirm** |
| D-04 | 24 Nov 2026 | **Start capturing scam sites in Week 1** (snapshot tool + seed list), not Week 4 | Scam sites go offline in weeks; without this the dataset could be too small | Collect only in Week 4 (risky) | Approved |
| D-05 | 24 Nov 2026 | **ML v2 = logistic regression that learns check weights** (main), Random Forest for comparison | ~100 labels is small; LR is stable, interpretable, and gives "learned weights" to compare with the hand-set rule weights | RF only (less interpretable, may overfit); no ML (proposal requires ML) | Approved |
| D-06 | 24 Nov 2026 | **Frozen test set** of 50 sites (25/25) chosen before training and never used to train or tune | Avoids data leakage; fair results | Cross-validation only | Approved |
| D-07 | 24 Nov 2026 | **Unknown signals are excluded** from the score. If fewer than 4 checks are known → "Not enough data" | Proposal rule "do not guess"; fairness | Treat unknown as risky (unfair to .pk sites) | Approved |
| D-08 | 24 Nov 2026 | **Price check simplified:** max advertised discount (≥50%) + median price vs one reference price per brand | Product-level price matching is not feasible in 8 weeks | Product-by-product comparison | Approved |
| D-09 | 24 Nov 2026 | **Database access with plain SQL (psycopg), no ORM** | Fewer concepts, easy to explain; ~8 tables | SQLAlchemy ORM | Approved |
| D-10 | 24 Nov 2026 | **Playwright only in the nightly job and on the laptop**, not on Render | Render free has little memory; Chromium is heavy | Playwright on the server (may crash) | Approved |
| D-11 | 24 Nov 2026 | **Gemini model ID stored in `.env`**; one call per site with structured JSON output; cache by content hash; template fallback | Model names change; free quota is small | Hard-coded model | Approved |
| D-12 | 24 Nov 2026 | **Email alerts via Gmail SMTP + App Password** | Free, no domain needed | Resend (100/day free, needs a domain to send to others) | Approved |
| D-13 | 24 Nov 2026 | **SSRF protection** on the buyer link check (block private/local IPs, only http/https on ports 80/443) | The server downloads user-supplied URLs; attackers could make it fetch internal addresses | No protection (unsafe) | Approved |
| D-14 | 24 Nov 2026 | **LLM output is checked, not trusted:** evidence quotes must exist in the page text; LLM signals have limited weight | Scam pages may contain text that tries to manipulate the LLM (prompt injection) | Trust the LLM fully | Approved |
| D-15 | 24 Nov 2026 | **Auth:** buyers need no login; one admin/demo login (password hash in env, signed session cookie) for the brand dashboard and review queue | Proposal says no real brand accounts in FYP | Full user accounts (out of scope) | Approved |
| D-16 | 24 Nov 2026 | Planning documents live in `docs/planning/`; `DAILY_LOG.md`, `THESIS.md`, `GUIDELINES.md` stay in the root; old `PLAN.md` **deleted** (24 Nov) and replaced by `MASTER_ROADMAP.md` + phase files, so only one plan exists | One source of truth | — | Approved |

| D-17 | 24 Nov 2026 | **All documents, code and comments in English.** Roman Urdu appears only as the app's user-facing output (explanations, disclaimer); conversation with Claude may be in Roman Urdu | Professional project documentation | — | Approved |

**Action:** tell Sir Tahir Abdullah about D-02 and D-03 at the next meeting (both change wording in the approved proposal). Record his answer here.
