# PROJECT_OVERVIEW: TrustMirror

**Status:** Planning complete, awaiting approval · **Last updated:** 24 Nov 2026

## 1. One line
TrustMirror is an AI-powered multi-agent system that warns Pakistani buyers about risky online shops **before they pay**, and finds websites that copy 10 well-known Pakistani clothing brands.

## 2. Problem
- Online shopping scams in Pakistan are rising. Shops take advance payment and deliver poor, different or no goods.
- Fake brand websites copy the brand name, logo and photos. Antivirus cannot catch them, because there is no virus, only false information.
- Scams peak during big sales (11.11, Eid). NCCIA warned buyers before the 11.11 sale.
- **Gap:** no free, automatic tool for Pakistani buyers that checks a shop link for scam signals, detects brand copies, and explains the risk in simple language.

Motivating cases (24 Nov 2026): `pksapphire.online` ("Sapphire Official", ~6-month-old domain, hidden owner, Gmail contact, empty social links, "Flat 50% OFF"; MalwareTips: High Risk); `khaadionline.store` (very low ScamAdviser score, hidden owner).

## 3. Users
| User | Need | In FYP |
| --- | --- | --- |
| **Buyer** (primary) | Check a shop link before paying | Full feature, free, no login |
| **Brand** | Know when copies of its site appear | Demo dashboard + email alerts (no real accounts or payments) |
| **Shop owner** | Ask for a correction if rated wrongly | Review-request form |
| **Admin** (Maryam) | Read review requests, run scans | Simple login |

## 4. Features
### Essential (must work for the final demo)
1. Buyer link check → score 0–100, level (Low 0–29 / Medium 30–59 / High 60–100).
2. 9 checks with evidence: domain age, owner, brand name, contact, payment, price, return policy, reviews, social links.
3. Reasons in English and Roman Urdu (LLM, with template fallback).
4. Official-site link when a brand copy is detected.
5. Discovery Agent for 10 brands (own keyword generator + dnstwist + crt.sh + buyer links).
6. Rule-based score (v1) + ML score (v2), compared on a frozen test set.
7. Nightly automatic scan (GitHub Actions).
8. Brand dashboard (demo login).
9. Safeguards: disclaimer, no "fake/fraud" wording, review request, no automatic reporting.
10. Evaluation: accuracy, precision, recall, F1, false-positive rate; user study (10–15 people).

### Optional (only if time allows, cut in this order)
1. Chrome extension (checks **only when the user clicks**).
2. Email alert digest styling and extra dashboard filters.
3. ML hyper-parameter tuning.

### Out of scope (decided)
Instagram/TikTok scanning, native mobile app, automatic takedown, real payments or subscriptions, small/growing brands, Urdu script and voice.

## 5. Constraints
- **Solo developer, 8 weeks** (25 Nov 2026 – 19 Jan 2027) + buffer to end of January 2027.
- **Free tools only**, no paid API.
- Windows laptop with Python, VS Code, Git, Node.js and Chrome installed.
- Free-tier limits (see `TECH_STACK.md`).

## 6. Main technical and practical limitations
1. The system cannot inspect actual goods; it estimates risk from signals.
2. Scam sites disappear quickly, so data must be captured early (snapshots from Week 1).
3. .pk domains: no RDAP service, and WHOIS data can be partial → `unknown`.
4. Small labelled dataset (~100 training + 50 test) → limited ML strength.
5. Some genuine new small shops share risk signals (new domain, WhatsApp contact) → possible false positives.
6. Labels taken from ScamAdviser/MalwareTips may share signals with our checks (circularity). Some labels must be set by hand from evidence.

## 7. Success criteria
- Live web app: a buyer pastes a link and gets a result with evidence in under 60 seconds (after the server wakes).
- Discovery runs every night for 10 brands without manual help.
- On the frozen 50-site test set: report all metrics honestly. **Target:** recall ≥ 0.80 for high-risk sites and false-positive rate ≤ 0.15. These are goals, not promises.
- Explanation clarity rated ≥ 4/5 on average by users.

## 8. Related files
`PROJECT_ARCHITECTURE.md` · `TECH_STACK.md` · `DATABASE_DESIGN.md` · `API_SPECIFICATION.md` · `MASTER_ROADMAP.md` · `PHASE_01.md` … `PHASE_09.md` · `PROGRESS_TRACKER.md` · `DECISION_LOG.md` · `KNOWN_ISSUES.md` · `TESTING_REPORT.md` · `CODING_READINESS_REPORT.md`
