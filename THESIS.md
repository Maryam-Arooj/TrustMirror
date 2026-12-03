# TrustMirror: Thesis (working draft)

**Title:** TrustMirror: An AI-Powered Multi-Agent System to Stop Online Shopping Scams and Fake Brand Websites in Pakistan
**Author:** Maryam Arooj (Roll No. 236114) · BS Computer Science, 7th Semester · GCUF Sub Campus Samundri
**Supervisor:** Sir Tahir Abdullah

> **How this file works:** this draft grows every week. Text marked **[TO FILL – Week n]** is written once that week's work is done. Chapters 1–3 are drafted from the approved proposal. Before final formatting, check the department's thesis template (front pages, fonts, citation style) with the supervisor.

---

## Front matter (Week 8)
- Title page, Declaration, Certificate of approval, Dedication, Acknowledgements
- **Abstract [TO FILL – Week 8]** (about 250 words: problem, method, results with numbers, conclusion)
- Table of contents, List of figures, List of tables, List of abbreviations

**Abbreviations:** AI (Artificial Intelligence), API (Application Programming Interface), COD (Cash on Delivery), CT (Certificate Transparency), DNS (Domain Name System), FPR (False-Positive Rate), LLM (Large Language Model), ML (Machine Learning), NCCIA (National Cyber Crime Investigation Agency), RDAP (Registration Data Access Protocol), TLD (Top-Level Domain).

---

## Chapter 1: Introduction

### 1.1 Background
Online shopping in Pakistan is growing fast, and so are online shopping scams. Buyers often cannot tell, before they pay, whether an online shop is genuine. Scam shops take advance payment and then deliver poor, different or no goods. A second, related problem is fake brand websites: they copy the name, logo and product photos of well-known Pakistani brands such as Khaadi and Sapphire to look trustworthy. Scam activity peaks during big sale events such as 11.11 and Eid. Before the 11.11 sale, the national cyber crime agency (NCCIA) warned buyers to verify sellers before buying.

The problem is global and growing. CTM360's FraudWear report (2026) identified more than 30,000 malicious fashion e-commerce domains in 80+ countries impersonating 350+ apparel brands, and Malwarebytes (March 2026) mapped a single fake-shop operation of over 20,000 domains. In Pakistan, setting up a website that pretends to be an authentic source is treated as spoofing under section 26 of the Prevention of Electronic Crimes Act 2016 **[verify the exact wording on the official Pakistan Code website before citing]**.

### 1.2 Problem statement
There is no free, automatic tool for Pakistani buyers that checks a shop link for scam signals, detects fake copies of Pakistani brands, and explains the risk in simple language before they pay.

### 1.3 Motivating cases (checked on 24 Nov 2026)
- **pksapphire.online** calls itself "Sapphire Official", but the real brand uses `sapphireonline.pk`. The domain was registered on 30 Apr 2026 (about 6 months old), the owner is hidden, the contact is a Gmail address, the social links are empty (`#`), it advertises "Flat 50% OFF", and its About page claims a history since 2014. MalwareTips rated it High Risk.
- **khaadionline.store** has a very low ScamAdviser trust score and a hidden owner.

### 1.3a A related scam outside this project's scope (observed 25 Nov 2026)
A genuine Pakistani clothing brand (verified Instagram account) warned its customers in an Instagram story about a **fake rider / courier scam**: after a customer places a genuine cash-on-delivery (COD) order, a scammer contacts them on WhatsApp, pretends to be the rider or a company employee, asks for the exact COD amount in advance, and promises delivery within a few hours. The brand reminded customers that COD means paying only when the parcel is at the door. **[Screenshot kept as evidence; the scammer's phone number is not reproduced in this thesis.]**
This case shows that advance-payment pressure is a common pattern in Pakistani online-shopping fraud. It is **not** a fake website, so TrustMirror cannot detect it directly; it is noted as future work (Chapter 6) and the result page includes a safety tip about COD.

### 1.4 Why existing protection fails
Antivirus software looks for malicious code. These sites contain no virus; they simply give false information. General trust-score sites do not search for brand copies by themselves and are not built around Pakistani scam patterns.

### 1.5 Objectives
1. Automatically discover websites that copy 10 well-known Pakistani clothing brands.
2. Check any shop link against 9 scam signals using a multi-agent system.
3. Produce a risk score (0–100) with evidence, explained in English and Roman Urdu.
4. Provide a brand dashboard with nightly monitoring and email alerts (demo).
5. Evaluate accuracy, precision, recall and false-positive rate on real websites, and compare rule-based and ML scoring.

### 1.6 Scope
Ten brands: Khaadi, Sapphire, Gul Ahmed, J. Junaid Jamshed, Alkaram Studio, Limelight, Maria B, Bonanza Satrangi, Nishat Linen, Sana Safinaz. Website links only (links shared by social media accounts are checked; the accounts themselves are not).
**Out of scope:** direct Instagram/TikTok scanning, a native mobile app, automatic takedown, real payments.

### 1.7 Contributions
1. A Pakistan-focused set of scam signals (advance-payment-only, no COD, WhatsApp/Gmail-only contact).
2. A brand-keyword discovery method. In an initial test it found 3 of 3 real copy domains, while dnstwist found 0.
3. Evidence-based explanations in Roman Urdu.
4. Two users (buyers and brands) in one free, automatic system.

### 1.8 Thesis organisation
Chapter 2 reviews related work. Chapter 3 describes the methodology and design. Chapter 4 covers implementation. Chapter 5 presents results and evaluation. Chapter 6 concludes and gives future work.

---

## Chapter 2: Literature Review and Related Work

### 2.1 Online shopping fraud
**[TO FILL – Week 1–2]** Types: non-delivery, counterfeit goods, brand impersonation. Find 3–5 sources (research papers, NCCIA/FIA advisories, news). *Note: every claim needs a real reference. Never add a citation you have not opened yourself.*

### 2.2 Domain-based detection
- **Typosquatting and lookalike domains.** Tools such as dnstwist generate spelling variations (character swaps, homoglyphs, hyphenation) of a domain and check which ones are registered. Limitation found in this project: brand + keyword + new TLD patterns (e.g. `pksapphire.online`) are not spelling variations, so they can be missed.
- **Certificate Transparency (CT).** Public logs of TLS certificates (RFC 6962) let anyone search for new HTTPS sites containing a brand name (e.g. through crt.sh). Limitation: wildcard certificates (e.g. Shopify `*.myshopify.com`) hide individual store names.
- **WHOIS / RDAP.** Domain registration data (creation date, registrar, privacy status). RDAP is the structured, JSON-based successor to WHOIS (RFCs 9082, 9083). Limitation: some country TLDs, including .pk, have no RDAP service, and WHOIS data can be partial.

### 2.3 Content-based and ML detection
**[TO FILL – Week 4]** Papers on detecting fraudulent e-commerce sites using page features and ML classifiers (Random Forest, logistic regression). Candidate sources found on 24 Nov 2026 (read them before citing): Bitaab et al., *Beyond Phish: Toward Detecting Fraudulent e-Commerce Websites at Scale* (IEEE S&P 2023); Sánchez-Paniagua et al., *Fraudulent E-Commerce Websites Detection Through Machine Learning* (HAIS 2021, Springer, pp. 267–279); the *Fraudulent and Legitimate Online Shops Dataset* (Mendeley Data, 2023, DOI 10.17632/m7xtkx7g5m.1); the ScamNet work on LLM-based detection of fraudulent shopping sites (code: github.com/mbitaab/scamNet). *Note: the dataset name "ELFW-2031" from the proposal could not be found and must not be cited unless verified (see KNOWN_ISSUES K-15).*

### 2.4 LLMs for text understanding and explanation
**[TO FILL – Week 4]** Using LLMs to extract structured signals from page text and to write user-friendly explanations; risks (hallucination) and how this project limits them (structured JSON output, evidence quotes, template fallback).

### 2.5 Existing tools
| Tool | What it does | What it does not do |
| --- | --- | --- |
| ScamAdviser | General trust score for a website | Does not discover fake sites by itself or name the copied brand; not focused on Pakistan |
| dnstwist | Lists lookalike domain names | No risk score or explanation; missed all 3 real copy domains in our test |
| BrandShield and similar | Brand-protection monitoring | Paid services for large international brands |
| **TrustMirror** | Scam check for any shop + brand-copy discovery + daily monitoring + Roman Urdu explanations | — |

### 2.6 Research gap
No free tool combines (a) automatic discovery of Pakistani brand copies, (b) Pakistan-specific scam signals, and (c) evidence-based explanations in Roman Urdu for buyers.

---

## Chapter 3: Methodology and System Design

### 3.1 Overall approach
TrustMirror is a multi-agent system. An orchestrator receives either a buyer's link or the nightly brand scan, and runs four agents in turn: Discovery, Domain, Content and Risk Judge. Results are stored in a PostgreSQL database (Neon) and shown on a web app, a brand dashboard, and optionally a Chrome extension.
**[Figure 3.1: Architecture diagram]** **[Figure 3.2: Use-case diagram]** **[Figure 3.3: Data-flow diagram]**

### 3.2 Brand registry
For each of the 10 brands: official domain(s), official social media links, keyword, and a reference price. A site on an official domain is labelled "Official". Ten Pakistani clothing brands (D-28); official domains verified online on 3 Dec 2026, stored with sources in `data/brands.csv` (D-29):
Khaadi (khaadi.com), Sapphire (sapphireonline.pk), Gul Ahmed (gulahmedshop.com, ideas.com.pk), J. Junaid Jamshed (junaidjamshed.com), Alkaram Studio (alkaramstudio.com), Limelight (limelight.pk), Maria B (mariab.pk, mariab.ae), Bonanza Satrangi (bonanzasatrangi.com), Nishat Linen (nishatlinen.com, nishatlinenuk.com), Sana Safinaz (sanasafinaz.com). Subdomains of an official domain count as official. One category keeps keywords, prices and discovery results comparable. Full table and reasons: master THESIS (Claude project) §3.2. **[TO FILL – P02: reference prices]**

### 3.3 Discovery Agent
Four sources:
1. **Brand-keyword generator:** brand name combined with common words (pk, official, online, store, shop, sale, outlet, pakistan, lawn, collection) and low-cost TLDs (com, pk, com.pk, online, store, shop, site, net, xyz, co), about 2,210 candidate names per brand, then checked with DNS.
2. **dnstwist** for spelling variations.
3. **crt.sh** (Certificate Transparency) for new HTTPS sites containing the brand name.
4. **Buyer-submitted links.**

### 3.4 Domain Agent
Uses RDAP or WHOIS to get the creation date (domain age), the registrar, and whether the owner's identity is hidden. If the data is missing (common for .pk), the value is marked "unknown" and is not guessed.

### 3.5 Content Agent
Downloads the page (requests and BeautifulSoup; Playwright for JavaScript-heavy pages). Rule-based extractors find phone numbers, addresses, email type, WhatsApp-only contact, payment options (COD or advance only), return policy, prices and discounts, and social links. An LLM (Gemini, free tier) reads the page text and returns structured JSON on official-brand claims, advance-payment terms and suspicious reviews, with short evidence quotes.

### 3.6 Risk Judge
**Version 1 (rules):** Risk = 100 × Σ(wᵢ·sᵢ) ÷ Σwᵢ, where sᵢ ∈ [0,1] is the signal of check i and wᵢ is its weight. Unknown checks are excluded. Levels: Low 0–29, Medium 30–59, High 60–100.
**Version 2 (ML):** logistic regression and Random Forest (scikit-learn), trained on about 100 labelled shops (genuine brand sites, and risky sites reported on ScamAdviser, MalwareTips or by buyers).
**[Table 3.1: checks, signal rules and weights]**

### 3.7 Explanation
The LLM writes the reasons in English and Roman Urdu, using the evidence. It never uses the words "fake" or "fraud", and every result carries the disclaimer. If the free LLM limit is reached, fixed templates are used, so the user never sees an error.

### 3.8 Automation
GitHub Actions runs discovery, checks and scoring every night for the 10 brands, and emails the brand when a new High-risk site appears.

### 3.9 Database design
**[TO FILL – Week 1: ER diagram + table list]**

### 3.10 Evaluation plan
About 50 real websites (25 genuine, 25 high-risk), kept separate from the training data, are checked through the running system. Metrics: accuracy, precision, recall, F1 and false-positive rate (genuine shops wrongly flagged). Rules-only and ML scoring are compared. 10–15 users rate how clear the explanations are.

### 3.11 Ethical, legal and security safeguards
Server-side request forgery protection when downloading user-supplied links; LLM output treated as untrusted (evidence quotes verified against the page text); risk levels with evidence instead of accusations; a disclaimer on every result; a review-request option for shop owners; no automatic reporting (a human always decides); read-only, rate-limited scanning; no personal data sent to the LLM. The system cannot inspect actual goods; it estimates risk from signals.

### 3.12 Tools
Python, FastAPI with Jinja2 HTML templates (web pages and API in one application), Neon (PostgreSQL), dnstwist, crt.sh, requests, BeautifulSoup, Playwright, python-whois, tldextract, Gemini API (free tier), scikit-learn, GitHub Actions, Render, Chrome extension (Manifest V3, optional, click-to-check only). *Design change from the proposal: Next.js/Vercel replaced by FastAPI + Jinja2 to keep a single codebase for a solo 8-week project (pending supervisor confirmation).*

---

## Chapter 4: Implementation **[TO FILL – Weeks 1–7]**
- 4.1 Development environment and project structure (Week 1)
- 4.2 Database implementation (Week 1)
- 4.3 Discovery Agent (Week 2) + code snippet + screenshot
- 4.4 Domain Agent (Week 3)
- 4.5 Content Agent: rules and LLM prompt/schema (Week 3)
- 4.6 Explanations and template fallback (Week 4)
- 4.7 Risk Judge: rules and ML training (Week 5)
- 4.8 Backend API (Week 5)
- 4.9 Web app and brand dashboard (Week 6) + screenshots
- 4.10 Nightly automation and email alerts (Week 7)
- 4.11 Deployment (Week 8)
- 4.12 Problems faced and how they were solved (take these from `DAILY_LOG.md`)

## Chapter 5: Results and Evaluation **[TO FILL – Weeks 2, 5, 7]**
- 5.1 Discovery results: sites found per brand and per source; generator vs dnstwist vs crt.sh (`results/discovery_counts.csv`)
- 5.2 ML training results: cross-validation, feature importance
- 5.3 Test-set results: rules vs ML, confusion matrices, accuracy, precision, recall, F1, FPR (`results/evaluation.csv`)
- 5.4 Case studies: pksapphire.online vs sapphireonline.pk (full result screens)
- 5.5 User study results (`results/user_study.csv`)
- 5.6 Discussion: what worked, what didn't, error analysis

## Chapter 6: Conclusion and Future Work **[TO FILL – Week 8]**
- 6.1 Summary of the work and objectives met
- 6.2 Limitations: cannot inspect real goods; .pk WHOIS limits; small labelled dataset; free-tier limits; websites change over time
- 6.3 Future work: detecting fake rider/courier messages on WhatsApp (e.g. a WhatsApp bot that checks numbers or messages reported by users); self-registration for small and growing businesses; premium brand plans; more brands and sectors (cosmetics, electronics, travel, banking); Instagram/TikTok detection; mobile app and WhatsApp bot; one-click reports to NCCIA and hosting companies; Urdu script and voice

---

## References (verified so far)
1. dnstwist, domain name permutation engine. https://github.com/elceef/dnstwist
2. crt.sh, Certificate Transparency log search. https://crt.sh
3. RFC 6962, Certificate Transparency (IETF, 2013).
4. RFC 9082 / RFC 9083, Registration Data Access Protocol (RDAP) query format and JSON responses (IETF, 2021).
5. IANA Root Zone Database, delegation record for .PK. https://www.iana.org/domains/root/db/pk.html
6. Google AI for Developers, Gemini API documentation (rate limits, structured outputs). https://ai.google.dev/gemini-api/docs
7. Neon documentation, Free plan limits. https://neon.com/docs
8. Render documentation, Deploy for Free. https://render.com/docs/free
9. CTM360, *FraudWear: Inside the Cyber Threat of Brand-Impersonating Online Stores* (2026). https://www.ctm360.com/reports/fraudwear-brand-impersonating-online-stores
9a. Malwarebytes, *Inside a network of 20,000+ fake shops* (18 March 2026). https://www.malwarebytes.com/blog/scams/2026/03/inside-a-network-of-20000-fake-shops
9b. MalwareTips report on pksapphire.online **[add exact URL and access date]**
10. ScamAdviser report on khaadionline.store. https://www.scamadviser.com/check-website/khaadionline.store (accessed 24 Nov 2026)
11. Pakistan Observer, *11.11 Mega Sale Alert: Pakistanis warned against Fake Discounts, Online Scammers* (Nov 2026). https://pakobserver.net/11-11-mega-sale-alert-pakistanis-warned-against-fake-discounts-online-scammers/
**Candidates to read and verify before citing:** Bitaab et al. (IEEE S&P 2023); Sánchez-Paniagua et al. (HAIS 2021); Fraudulent and Legitimate Online Shops Dataset (Mendeley Data, 2023, DOI 10.17632/m7xtkx7g5m.1).
**[More academic papers to add in Weeks 1–4]**
