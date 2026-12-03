# PHASE 03: Discovery Agent
**Week 2 · 2–8 Dec 2026 · Status: NOT STARTED · Depends on: Phase 02**

## 1. Objective
For each brand, automatically find live domains that use the brand name, and store them with their source.

## 2. Requirements
- R1 Keyword generator: brand keyword × words {pk, official, online, store, shop, sale, outlet, pakistan, lawn, collection} as prefix, suffix and hyphenated, plus the bare keyword × TLDs {com, pk, com.pk, online, store, shop, site, net, xyz, co}. About 2,210 names per brand.
- R2 DNS check (A/AAAA or NS) with a 3 s timeout, 20 threads.
- R3 dnstwist registered variations of the official domain.
- R4 crt.sh `%keyword%` query: once per brand per run, 15 s gap, 3 retries, never crashes the run.
- R5 Buyer reports from `buyer_reports` that contain the keyword.
- R6 Merge, de-duplicate, remove official domains, upsert into `domains` (source, first_seen).
- R7 A per-brand count report → `results/discovery_counts.csv` (generator / dnstwist / crt.sh / buyer / overlap / total).

## 3. Tasks
1. Port the generator from `scripts/trustmirror_laptop_test.py` → `app/agents/discovery.py::generate_candidates(keyword)`.
2. `resolve_many(names)` with ThreadPoolExecutor.
3. `dnstwist_candidates(official_domain)` using `dnstwist.run(domain=..., registered=True, format='null')` (add `dnstwist` to requirements).
4. `crtsh_candidates(keyword)` with retries; parse `name_value`, split newlines, strip `*.`, reduce to the registered domain.
5. `discover(brand)` → merged list with sources → `save_domains()`.
6. `scripts/run_discovery.py --brand sapphire` and `--all`.
7. Run for all 10 brands; save the count report; capture the 5 most suspicious new finds with `capture_site.py` and add them to `seed_links.csv`.

## 4. Implementation approach
Pure functions + one DB save function; each source wrapped in try/except so one failure does not stop the others. Results are logged per source.

## 5. Files
`app/agents/discovery.py`, `app/core/domain_utils.py`, `scripts/run_discovery.py`, `tests/test_discovery.py`, `results/discovery_counts.csv`.

## 6. Dependencies
Phase 02 (brands table); dnstwist, dnspython, tldextract.

## 7. Expected output
A `domains` table filled with candidates per brand and a count report ready for thesis Ch 5.1.

## 8. Risks
- Too many DNS queries → the home router/ISP is slow → lower to 10 threads.
- Parked domains (registered but only ads) resolve too → they are kept here; the Content Agent will show "no shop" later.
- crt.sh down → recorded as 0 with status "failed" in the report; not a phase failure.
- **Weakness:** brand keywords that are common words (e.g. "limelight") give many unrelated domains → keep them, and let the Brand-name check decide; note it in KNOWN_ISSUES.

## 9. Validation criteria
- The generator for "sapphire" returns ~2,210 unique names, including `pksapphire.online` and `sapphirepk.online`.
- The official domain never appears in the output.
- Running discovery twice does not create duplicate rows.
- `--all` finishes for 10 brands without crashing (even if crt.sh fails).

## 10. Testing requirements
Unit tests: generator count and examples; official-domain exclusion; crt.sh parser on a saved sample JSON (no network); de-duplication.

## 11. Definition of Done
Validation passes, the count report is saved, the 5 captures are done, tests are green, docs and tracker are updated, pushed.
