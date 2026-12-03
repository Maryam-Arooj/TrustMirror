# PHASE 04: Domain Agent & Content Agent
**Week 3 · 9–15 Dec 2026 · Status: NOT STARTED · Depends on: Phase 03**

## 1. Objective
For any domain, produce the domain facts and the page signals needed by all 9 checks, safely.

## 2. Requirements
- R1 Domain Agent: RDAP (`rdap.org`) → python-whois fallback; .pk → WHOIS only. Output: created_on, age_days, registrar, owner_hidden (yes/no/unknown), data_source.
- R2 Safe fetcher (D-13): http/https only, ports 80/443, block private/loopback/link-local/reserved IPs (checked after DNS and after every redirect), max 5 redirects, timeout 15 s, max 3 MB, browser-like User-Agent.
- R3 Playwright fallback when the text is < 500 characters (laptop/nightly only; off on the server via `APP_ENV`).
- R4 Rule extractors: Pakistani phones; addresses (keywords: street, road, block, plaza, Lahore, Karachi, …); emails + free-mail flag; WhatsApp links; payment terms (COD/cash on delivery vs advance/bank transfer/JazzCash/Easypaisa only); return/exchange/refund policy link or text; social links (empty `#`, missing, or not matching the brand's official accounts); prices (Rs/PKR) → median; "% off" → max discount. Also check the "Contact", "Return policy" and "FAQ" pages if linked (max 3 extra pages).
- R5 Gemini call (one per content hash): pydantic schema `{claims_official, claimed_brand, advance_payment_only, cod_available, reviews_suspicious, evidence: [str]}`. Page text inside delimiters; evidence quotes verified in the text (D-14). On error/limit → `llm_status`, fields unknown.
- R6 Results saved in `domain_info` and `page_signals`.

## 3. Tasks
1. `app/agents/domain_agent.py` + tests on saved RDAP/WHOIS samples.
2. `app/core/safe_fetch.py` + tests for blocked addresses (127.0.0.1, 10.x, 192.168.x, 169.254.169.254, localhost).
3. `app/agents/extractors.py`, one function per signal, each with tests on small HTML strings.
4. `app/agents/llm_client.py` (schema, delimiters, quote verification, cache lookup by content_hash).
5. `app/agents/content_agent.py` combines fetch + extractors + LLM.
6. `scripts/check_one.py <url>` prints all facts and signals (no score yet).
7. Run on 8 sites (4 official, 4 from seed_links/snapshots); take screenshots of the outputs for the thesis.

## 4. Implementation approach
Each extractor returns `(value, evidence_text)`. Everything returns `unknown` instead of raising. Snapshots are used as offline test inputs when sites are down.

## 5. Files
`app/agents/domain_agent.py`, `app/core/safe_fetch.py`, `app/agents/extractors.py`, `app/agents/llm_client.py`, `app/agents/content_agent.py`, `app/core/models.py`, `scripts/check_one.py`, `tests/test_extractors.py`, `tests/test_safe_fetch.py`, `tests/test_domain_agent.py`.

## 6. Dependencies
Phase 02 (Gemini works), Phase 03 (domains to test).

## 7. Expected output
`check_one.py https://pksapphire.online` (or its snapshot) shows domain age ~6–7 months, owner hidden, Gmail contact, empty social links, a 50% discount claim, and an LLM claim of "official".

## 8. Risks
- WHOIS formats differ → parse a few common date formats; otherwise `unknown`.
- Sites block bots (403/Cloudflare) → `fetch_method=failed`, content checks unknown; never try to bypass the protection.
- Shopify themes hide prices in JS → Playwright fallback (nightly).
- Prompt injection in page text → mitigated by R5; LLM weight is capped in Phase 06.

## 9. Validation criteria
- All SSRF tests blocked; a normal site fetches fine.
- Extractor tests pass (≥ 2 cases per extractor: present and absent).
- On 4 official sites: no "advance only", a return policy found, social links match.
- LLM evidence quotes all appear in the page text.

## 10. Testing requirements
Unit tests (offline, with saved samples) + one manual run of 8 sites recorded in `TESTING_REPORT.md`.

## 11. Definition of Done
Validation passes, `TESTING_REPORT.md` has the 8-site table, docs and tracker updated, pushed.
