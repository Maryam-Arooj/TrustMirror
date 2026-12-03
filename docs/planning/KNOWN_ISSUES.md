# KNOWN_ISSUES

Known limitations and open problems. Each has an owner phase and a plan. **Last updated:** 24 Nov 2026

| ID | Issue | Impact | Plan / mitigation | Phase | Status |
| --- | --- | --- | --- | --- | --- |
| K-01 | Brand domains not all verified by hand | Wrong registry → wrong brand-name check | Desk check 24 Nov: 7 confirmed by sources (J. Junaid Jamshed now confirmed); only Bonanza Satrangi still uncertain (see PHASE_02 R1); all 10 to be opened by hand | P02 | Partly resolved |
| K-02 | Scam sites go offline quickly | Dataset too small | Capture from Week 1 (D-04); snapshots | P02–P05 | Open |
| K-03 | .pk has no RDAP; WHOIS may be partial | Domain age/owner unknown for .pk | WHOIS fallback; `unknown` excluded from the score | P04 | Accepted limitation |
| K-04 | Small dataset (~100 train) | ML may be weak or overfit | LR + CV; report honestly; rules remain | P06 | Accepted limitation |
| K-05 | Label circularity and label noise. Evidence found 24 Nov: ScamAdviser rates `pk.sapphireonline.pk` (an official Sapphire subdomain) as "Likely Unsafe", but rates `junaidjamshedofficials.com` (not official) as safe; Trustpilot pages of the real brands are full of "scam" reviews that are really customer-service complaints | Results may look better or worse than reality; wrong labels | ≥ 30% of the high-risk labels set by hand from evidence; state it in the thesis | P05 | Open |
| K-06 | Genuine new small shops can look risky | False positives | Brand-copy signal weighted high; "estimate" wording; review requests; FPR reported | P06–P08 | Accepted limitation |
| K-07 | crt.sh unstable, JSON API unofficial | Missed discoveries some nights | Retries; skip; 3 other sources | P03 | Accepted |
| K-08 | Gemini free quota and model changes | Missing LLM signals/explanations | Cache, model ID in env, template fallback | P04–P05 | Accepted |
| K-09 | Render free sleeps and restarts | Slow first load; in-memory rate limit resets | Open `/health` before demos; acceptable for FYP | P09 | Accepted |
| K-10 | Generic brand keywords (e.g. "limelight") match unrelated domains | Noise in discovery | Brand-name check + content checks decide; note in thesis | P03 | Open |
| K-11 | Bot protection (Cloudflare) blocks fetching | Content checks unknown | Never bypass; mark unknown | P04 | Accepted |
| K-12 | Shopify `*.myshopify.com` stores are not in crt.sh | Missed discoveries | Buyer reports + direct name checks | P03 | Accepted |
| K-13 | D-02 (no Next.js) and D-03 (click-only extension) differ from the proposal | Supervisor may object | Ask at the P02 checkpoint; plan B: Next.js would add ~1 week (use the buffer) | P02 | **Waiting for supervisor** |
| K-14 | Python version on the laptop not confirmed | Some packages may not install | Check in P01 | P01 | Open |
| K-15 | The dataset name "ELFW-2031" (in the proposal and context file) could not be found in a search on 24 Nov 2026. Two real public datasets were found instead: the "Fraudulent and Legitimate Online Shops Dataset" (Mendeley Data, 2023, 1,140 shops, Kaunas University of Technology) and FFW-282 (Universidad de León, available on request) | A wrong dataset name in the thesis would hurt credibility | Do not cite "ELFW-2031" unless its source is found. If a public dataset is used, cite the Mendeley dataset by its DOI (10.17632/m7xtkx7g5m.1). Note: it is not Pakistan-specific, so use it only for comparison or extra training, never as the test set | P05 | Open |
| K-17 | Seed links come from reports that are 1–2 years old; many sites may already be offline | Fewer live high-risk sites | Capture any that are still live immediately in P02; for offline ones keep the public report as evidence; keep searching weekly (NCCIA advisories, Facebook/Reddit complaints, discovery results) | P02–P05 | Open |
| K-16 | Brands have official regional sites (.ae, UK, USA) | The brand's own sites would be flagged as copies | Add them to `other_domains` in the registry | P02 | Open |
