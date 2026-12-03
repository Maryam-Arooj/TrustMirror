# PHASE 02: Brand Registry, Database & Early Data Capture
**Week 1 · 27 Nov – 1 Dec 2026 · Status: NOT STARTED · Depends on: Phase 01**

## 1. Objective
The database is live with 10 verified brands, the Gemini key works, and capturing of suspicious sites has started (D-04).

## 2. Requirements
- R1 All 10 official domains verified by hand. Desk check on 24 Nov 2026 (from public sources, **still to be opened and confirmed by hand**):

  | Brand | Main domain | Status (24 Nov) | Other official domains to add to the registry |
  | --- | --- | --- | --- |
  | Khaadi | khaadi.com | Verified earlier | uk.khaadi.com, pk.khaadi.com (subdomains) |
  | Sapphire | sapphireonline.pk | Verified earlier | pk.sapphireonline.pk (subdomain) |
  | Gul Ahmed | gulahmedshop.com | Confirmed by sources | ideas.com.pk (Ideas sub-brand), gulahmed.com (corporate) |
  | J. Junaid Jamshed | junaidjamshed.com | Confirmed (ScamAdviser: very old, high traffic) | uk.junaidjamshed.com, junaidjamshed.ae (check) |
  | Alkaram Studio | alkaramstudio.com | Confirmed (site's own About page) | ae.alkaramstudio.com (subdomain) |
  | Limelight | limelight.pk | Confirmed by sources | — |
  | Maria B | mariab.pk | Confirmed by sources | mariabusa.com, mariab.ae |
  | Bonanza Satrangi | bonanzasatrangi.com | Weak evidence only | Check by hand |
  | Nishat Linen | nishatlinen.com | Confirmed (parent company site links to it) | nishatlinenuk.com, nishatlinenuae.com |
  | Sana Safinaz | sanasafinaz.com | Confirmed by sources | — |

  **Important:** regional official sites (.ae, UK, USA) must be in `other_domains`, otherwise the system would wrongly flag the brand's own sites (K-16).
- R2 `brands.csv` extended: name, keyword, official_domain, other_domains, instagram_url, facebook_url, reference_price_pkr, verified_on.
- R3 Neon project + `DATABASE_URL` in `.env`; all tables from `DATABASE_DESIGN.md` created.
- R4 10 brands loaded; re-running the loader does not duplicate rows (upsert).
- R5 Gemini key + model ID in `.env`; a structured-JSON test call succeeds.
- R6 `scripts/capture_site.py <url>` saves HTML, visible text, a screenshot (Playwright, laptop), WHOIS/RDAP output and the date into `data/snapshots/<domain>/`.
- R7 `data/seed_links.csv` started (**7 links already added on 24 Nov 2026** from MalwareTips, ScamAdviser, Trustpilot and the own generator; none opened or verified live yet): url, brand_targeted, why_suspicious, source, evidence_url, found_on, candidate_label, live_status. **Target: 15 links by the end of Week 1, 30 by the end of Week 2.**

## 3. Tasks
1. Open each brand's official site; note the domain, official Instagram/Facebook and one reference product price → update `brands.csv`.
2. Create the Neon account/project; copy the connection string into `.env`.
3. `app/db/connection.py` (get_conn using `DATABASE_URL`) → test `SELECT now()`.
4. `app/db/schema.sql` → `scripts/init_db.py` runs it.
5. `scripts/load_brands.py` (INSERT … ON CONFLICT (name) DO UPDATE).
6. AI Studio: create the key, copy the current free Flash model ID → `scripts/test_gemini.py` (pydantic schema, e.g. `{"is_shop": bool}`).
7. `pip install playwright` → `playwright install chromium` → `scripts/capture_site.py`.
8. Capture pksapphire.online, sapphirepk.online, khaadionline.store (if still online) + 2 official sites. Start `seed_links.csv` from ScamAdviser, MalwareTips, Facebook/Reddit complaints, and the old test script's results.
9. Ask Sir Tahir about D-02 and D-03; record the answer in `DECISION_LOG.md`.

## 4. Implementation approach
Plain SQL files; psycopg context managers; all secrets from `.env`; capture is read-only (no clicking, no forms).

## 5. Files
`data/brands.csv`, `app/db/connection.py`, `app/db/schema.sql`, `scripts/init_db.py`, `scripts/load_brands.py`, `scripts/test_gemini.py`, `scripts/capture_site.py`, `data/seed_links.csv`, `docs/design.md` (use-case + ER diagram, can be hand-drawn then photographed).

## 6. Dependencies
Phase 01; Neon, Google AI Studio accounts; playwright.

## 7. Expected output
10 rows in `brands`; Gemini JSON works; at least 5 sites captured; at least 15 seed links.

## 8. Risks
- A brand has 2 domains (e.g. a .pk and a .com) → use `other_domains`.
- The Gemini free tier is not available for the chosen model → choose another Flash/Flash-Lite model shown as free in AI Studio.
- The known fake sites are already offline → record that in `KNOWN_ISSUES.md`; use any older evidence (MalwareTips page) for the thesis.

## 9. Validation criteria
- `SELECT count(*) FROM brands` = 10; every row has `verified_on`.
- Running `load_brands.py` twice still gives 10 rows.
- `test_gemini.py` prints valid parsed JSON.
- `data/snapshots/` has ≥ 5 folders, each with html, text, png and whois files.

## 10. Testing requirements
`tests/test_db.py` (connection + brand count); `tests/test_brands_csv.py` (10 rows, no empty official_domain, all lowercase domains).

## 11. Definition of Done
All criteria pass; supervisor asked about D-02/D-03; tracker + log updated; pushed.
