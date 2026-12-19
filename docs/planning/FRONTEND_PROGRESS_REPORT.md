# FRONTEND_PROGRESS_REPORT

**Date:** 19 Dec 2026 (second audit, after the local code was pushed) · **Checked:** GitHub repo `Maryam-Arooj/TrustMirror`, branch `main`, commit `e6410e4` ("Add full frontend and tests") · **Compared with:** PHASE_07.md and decisions D-35 to D-39

## 1. Summary
The full frontend is now on GitHub. All planned screens from P07 and D-35 to D-39 exist and open without errors. The mock-data version of P07 is about **85% complete**. What is left is mostly validation and recording (Lighthouse, real phones, screenshots), two small mobile fixes (buttons under 44 px), and the parts that need the database (saving reviews, one brand per login).

**Tests:** 106 passed, 0 failed (`pytest -q`, 19 Dec). D-39 reported 103; three more tests were added since.

**Secrets check:** no `.env` or key file is committed (`.gitignore` blocks `.env`; only `.env.example` is in the repo). `backend/config.py` reads `GEMINI_API_KEY` and `DATABASE_URL` from the environment, with empty defaults. No hard-coded keys found.

## 2. Planned frontend vs GitHub
| Item (source) | Status | Evidence |
| --- | --- | --- |
| Buyer check page: paste box, Check button, progress steps (P07 task 1) | Done | `home.html`, route `/`, `/scan` |
| Security Report: gauge, level, official link, reason cards, passed checks, confidence, breakdown with formula, disclaimer (P07 task 2, D-37) | Done | `report.html`, route `/report/{scan_id}` |
| EN / Roman Urdu toggle | Done | `frontend/i18n/strings.json`, `?lang=ur`, remembered in a cookie |
| Report tabs: Overview, Domain & WHOIS, SSL, DNS & server, Content, Similarity, Location, Screenshot, Score breakdown (D-37, D-38, D-39) | Done | 9 tab panels in `report.html` |
| Export PDF (via print) | Done | "Export PDF" button with print styles |
| 6 result states (P07 task 3) | Done | Checked with the example links: pksapphire.online = scored, sapphireonline.pk = official, wikipedia.org = not_a_shop, newstylehub.pk = not_enough_data, slowshop.pk = unreachable, abc-xyz-123 = invalid_url |
| "Demo data" badge on mock results (D-35) | Done | Badge and note in `report.html`; "Demo" status dot in the sidebar |
| PWA: manifest, icons (192, 512, maskable, SVG), service worker with offline page (P07 task 4) | Done | `manifest.webmanifest`, `sw.js` served from site root, `/offline` |
| Android share target (P07 task 4) | Done in code | `share_target` in manifest; `/share` finds the link in shared text and opens home with it filled in (tested). Not yet tested on a real phone |
| Brand dashboard with login, KPIs, charts (P07 task 5, D-37) | Done (demo login) | `dashboard.html`; `/dashboard`, `/domains`, `/live`, `/map`, `/network` redirect to `/login` when logged out, `/api/live` returns 401 |
| Impersonating domains table + filters + detail panel (D-37) | Done | `domains.html` |
| Scan history (D-37) | Done (in memory) | `history.html`, `backend/history.py`; resets when the server restarts until Neon (P02) |
| Review request form (P07 task 6) | Partly | Form and thank-you page work, but nothing is saved. P07 says it saves to the `reviews` table, which needs the database (P02) |
| About page (D-35) | Done | `about.html` |
| Live monitor `/live`, polls `/api/live` (D-38) | Done (simulated feed, labelled) | `live.html`, `backend/live.py` |
| Threat map `/map` with haversine distance (D-38) | Done | `map.html`, `backend/geo.py`, `world.svg` (land only, no borders) |
| Similarity page `/similarity` and report Similarity tab (D-39) | Done | `similarity.html`, `backend/similarity.py`, `data/demo/similarity.json` (5 pairs) |
| Network graph `/network` with campaigns (D-39) | Done | `network.html`, `backend/network.py` (union-find) |
| Self-hosted fonts and icons (D-37) | Done | `frontend/static/vendor/` (IBM Plex woff2, Tabler icon subset) |
| `backend/lexical.py`, `backend/history.py` (D-37) | Done | Both present and tested |

## 3. P07 validation (mock-data round)
| Criterion | Result |
| --- | --- |
| 360 px: no horizontal scroll | **Pass.** Checked 15 pages (all main pages, logged in and out, EN and Roman Urdu): page width stays 360 px |
| 360 px: buttons ≥ 44 px | **Fail on small buttons.** `.btn--sm` buttons are 34 px tall ("Open" on History, "Details" on Domains, "View all" on Home and Dashboard, "Pause" on Live) and the Paste button is 40 px. Fix: give `.btn--sm` and `.field__paste` a `min-height: 44px` in `app.css` |
| Lighthouse: PWA installable, accessibility ≥ 90 | Not run yet |
| Share from Android Chrome / Instagram opens TrustMirror | Server side works; not tested on a phone yet |
| All 6 result states display | **Pass** (see section 2) |
| Dashboard login; one brand cannot see another brand's data | **Partly.** Login gate works, but it is a demo login (any email and password) and all brands see all data. Real per-brand accounts need the database (P02) |
| Tested on 2 real phones | Not recorded yet |

## 4. Anything extra that we did not plan?
- `Claude outputs/` folder in the repo root (11 screenshots). These look like working screenshots. Move the useful ones to `docs/screenshots/` (empty now, and the thesis needs them for Ch 4.9) and delete the folder.
- `docs/TrustMirror Overview.docx`, `docs/TrustMirror Proposal.docx`, `docs/design/LOVABLE_PROMPT.md`: documents, fine to keep.
- `scripts/make_demo_shots.py` and `scripts/demo_shots/`: makes the demo screenshots of fake shops. Fine, it supports the labelled demo data.
- No third-party themes or unknown libraries. `tests/test_structure.py` (folder rule, D-34) passes.

## 5. Backend estimate (from the real code)
The web layer and the scoring are real; the data-collecting agents are not built yet.
- **Real and tested:** 9-check scoring formula (`scoring/rules.py`), orchestrator with all 6 states, URL normalising, brand list, lexical name similarity, similarity combine formula, union-find campaigns, haversine/map maths, all page routes.
- **Still stubs (P02 to P06):** Domain Agent (12 lines), Content Agent (14 lines), Discovery Agent (7 lines), safe fetch (8 lines), all integrations (WHOIS, crt.sh, Gemini, email are empty files), database (models only, no connection), ML model.
- **Estimate:** about **25 to 30%** of the backend is done. Agent results for the example sites still come from `data/demo/`.

## 6. Docs out of date
- `PROGRESS_TRACKER.md` still says P07 NOT STARTED. It should say IN PROGRESS (mock-data version done, validation pending).
- `TECH_STACK.md` still says "Pico.css or plain". D-37 replaced it with a custom dark design (`app.css`, self-hosted IBM Plex + Tabler icons).

## 7. Next steps
1. Fix the small buttons (min-height 44 px), then re-check at 360 px.
2. Run Lighthouse on Home and Report; record PWA and accessibility scores.
3. Test install + share target on 2 real phones; save phone and desktop screenshots to `docs/screenshots/`.
4. Move or delete `Claude outputs/`.
5. Update `PROGRESS_TRACKER.md` and `TECH_STACK.md`.
6. After P02: save reviews to the `reviews` table and add real per-brand logins.
