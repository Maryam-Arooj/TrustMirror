# DATABASE_DESIGN (Neon PostgreSQL)

**Last updated:** 24 Nov 2026 · Plain SQL with psycopg (D-09) · Created in Phase 2

## 1. Entity overview
```
brands 1───* domains 1───* domain_info
                │   1───* page_signals
                │   1───* risk_results
                │   1───* review_requests
brands 1───* alerts *───1 domains
buyer_reports (standalone; linked to domains by name)
```

## 2. Tables
### brands
| Column | Type | Notes |
| --- | --- | --- |
| id | SERIAL PK | |
| name | TEXT NOT NULL UNIQUE | "Sapphire" |
| keyword | TEXT NOT NULL | "sapphire" (used by the generator) |
| official_domain | TEXT NOT NULL | "sapphireonline.pk" |
| other_domains | TEXT[] | other official domains, if any |
| instagram_url, facebook_url | TEXT | official accounts |
| reference_price_pkr | INTEGER | typical price of one reference product (D-08) |
| alert_email | TEXT | demo: Maryam's email |
| verified_on | DATE | when it was checked by hand |

### domains
| Column | Type | Notes |
| --- | --- | --- |
| id | SERIAL PK | |
| domain | TEXT NOT NULL UNIQUE | registered domain, lowercase |
| brand_id | INT FK → brands NULL | matched brand, if any |
| source | TEXT | generator / dnstwist / crtsh / buyer / manual |
| is_official | BOOLEAN DEFAULT false | |
| first_seen | TIMESTAMPTZ DEFAULT now() | |
| last_checked | TIMESTAMPTZ | |

### domain_info
| Column | Type | Notes |
| --- | --- | --- |
| id | SERIAL PK | |
| domain_id | INT FK → domains | |
| created_on | DATE NULL | NULL = unknown |
| age_days | INT NULL | |
| registrar | TEXT NULL | |
| owner_hidden | TEXT | 'yes' / 'no' / 'unknown' |
| data_source | TEXT | rdap / whois / none |
| fetched_at | TIMESTAMPTZ DEFAULT now() | |

### page_signals
| Column | Type | Notes |
| --- | --- | --- |
| id | SERIAL PK | |
| domain_id | INT FK | |
| fetched_at | TIMESTAMPTZ DEFAULT now() | |
| fetch_method | TEXT | requests / playwright / failed |
| http_status | INT | |
| content_hash | TEXT | SHA-256 of the cleaned text (LLM cache key) |
| rule_signals | JSONB | phones, emails, whatsapp, cod, advance_only, return_policy, social_status, max_discount_pct, median_price, … |
| llm_signals | JSONB NULL | claims_official, claimed_brand, advance_payment_only, cod_available, reviews_suspicious, evidence[] |
| llm_status | TEXT | ok / limit / error / skipped |

### risk_results
| Column | Type | Notes |
| --- | --- | --- |
| id | SERIAL PK | public result id in URLs |
| domain_id | INT FK | |
| checked_at | TIMESTAMPTZ DEFAULT now() | |
| mode | TEXT | buyer / nightly / evaluation |
| checks | JSONB | 9 checks: {name, signal (0–1 or null), status, evidence} |
| rules_score | INT NULL | NULL when "not enough data" |
| ml_score | INT NULL | after Phase 6 |
| final_score | INT NULL | the score shown (rules until ML is validated) |
| level | TEXT | low / medium / high / not_enough_data |
| reasons_en, reasons_ur | TEXT[] | |
| explanation_source | TEXT | llm / template |
| official_site | TEXT NULL | for brand copies |

### review_requests
id SERIAL PK · domain TEXT · result_id INT NULL · name TEXT · email TEXT · message TEXT (max 2000 chars) · created_at TIMESTAMPTZ · status TEXT ('new'/'reviewed') · admin_note TEXT

### alerts
id SERIAL PK · brand_id INT FK · domain_id INT FK · result_id INT FK · sent_at TIMESTAMPTZ · UNIQUE(brand_id, domain_id)

### buyer_reports
id SERIAL PK · domain TEXT · submitted_at TIMESTAMPTZ (no personal data)

## 3. Indexes
`domains(domain)` unique · `domains(brand_id)` · `risk_results(domain_id, checked_at DESC)` · `page_signals(content_hash)`

## 4. Storage estimate
About 10 brands × ~50 domains × a few results ≈ thousands of rows of text/JSON → well under 50 MB. No HTML or images in the DB (snapshots stay on the laptop).

## 5. Data that stays outside the DB
`data/snapshots/` (HTML + screenshot per captured site, laptop only, not in Git), CSV datasets in `data/`, evaluation outputs in `results/`.
