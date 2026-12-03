# API_SPECIFICATION

**Last updated:** 24 Nov 2026 · FastAPI · Swagger docs at `/docs`

## 1. JSON API
| Method | Path | Auth | Request | Response |
| --- | --- | --- | --- | --- |
| GET | `/health` | Public | — | `{"status":"ok","db":"ok"}` |
| POST | `/api/check` | Public, rate-limited (10 per 10 min per IP) | `{"url": "https://pksapphire.online"}` | `CheckResult` (below) |
| GET | `/api/result/{id}` | Public | — | `CheckResult` |
| GET | `/api/brands` | Admin | — | list of brands + counts by level |
| GET | `/api/brands/{id}/sites?level=high` | Admin | — | discovered domains with the latest result |
| POST | `/api/review-request` | Public | `{domain, result_id?, name, email, message}` | `{"status":"received"}` |

### CheckResult
```json
{
  "result_id": 123,
  "domain": "pksapphire.online",
  "score": 88,
  "level": "high",
  "method": "rules",
  "brand_match": {"brand": "Sapphire", "official_site": "https://sapphireonline.pk"},
  "checks": [
    {"name": "domain_age", "status": "risky", "signal": 1.0, "evidence": "Registered 30 Apr 2026 (208 days ago)"},
    {"name": "owner", "status": "unknown", "signal": null, "evidence": "WHOIS data not available"}
  ],
  "reasons_en": ["..."],
  "reasons_ur": ["..."],
  "explanation_source": "llm",
  "disclaimer_en": "This is an automated risk estimate based on public signals, not a legal judgment. Verify before paying.",
  "disclaimer_ur": "Yeh public signals par mabni automatic risk andaza hai, qanooni faisla nahi. Payment se pehle tasdeeq karein.",
  "checked_at": "2026-12-28T10:00:00+05:00",
  "cached": false
}
```
`status` per check: `ok` / `warning` / `risky` / `unknown`. `level`: `low` / `medium` / `high` / `not_enough_data`.

### Errors
| Code | When | Body |
| --- | --- | --- |
| 400 | Invalid URL, blocked address (SSRF rule) | `{"error":"invalid_url","message":"..."}` |
| 429 | Rate limit | `{"error":"rate_limited"}` |
| 502 | Site could not be fetched | Result still returned with content checks `unknown` (not an error) where possible |
| 500 | Unexpected | Generic message, details only in logs |

## 2. Web pages (Jinja2)
| Path | Auth | Page |
| --- | --- | --- |
| `/` | Public | Link box, how it works, disclaimer |
| `POST /check` | Public | Form submit → redirect to `/result/{id}` |
| `/result/{id}` | Public | Score, level, check cards, EN/UR toggle, official site, disclaimer, "Request review" |
| `/review/{result_id}` | Public | Review-request form |
| `/about` | Public | Method, limitations, safeguards |
| `/login`, `/logout` | — | Admin/demo login |
| `/brands` | Admin | 10 brands with counts |
| `/brands/{id}` | Admin | Discovered sites table, filters, evidence |
| `/admin/reviews` | Admin | Review-request queue |

## 3. External integrations
| Service | Call | Limits handling |
| --- | --- | --- |
| Gemini | 1 structured-JSON call per page (signals) + 1 per result (explanation) | Cache by content hash / result; on 429 or error → `unknown` / template |
| rdap.org | `GET https://rdap.org/domain/{domain}` | Timeout 10 s; fallback python-whois; .pk → WHOIS only |
| crt.sh | `GET https://crt.sh/?q=%25{keyword}%25&output=json` | Nightly only, 1 per brand, 15 s gap, 3 retries, skip on failure |
| Gmail SMTP | `smtp.gmail.com:587` STARTTLS | Nightly only, 1 digest per brand |
