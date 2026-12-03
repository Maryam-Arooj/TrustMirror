# PHASE 07: Web Interface (FastAPI + Jinja2)
**Week 6 · 30 Dec 2026 – 5 Jan 2027 · Status: NOT STARTED · Depends on: Phase 06**

## 1. Objective
A simple, clear, mobile-friendly website for buyers, the brand dashboard (demo), and review requests.

## 2. Requirements
- R1 Pages from `API_SPECIFICATION.md` §2, sharing one `base.html` layout.
- R2 Result page: score + coloured level, one card per check (status icon, evidence), EN / Roman Urdu toggle (vanilla JS), official-site link for brand copies, disclaimer (both languages), "Request review" button, check time.
- R3 Loading state on the home page (the check can take up to 60 s; the Render wake-up takes longer).
- R4 Admin login (D-15): password hash (bcrypt or pbkdf2 from hashlib) in env, signed session, logout; `/brands`, `/brands/{id}`, `/admin/reviews` protected.
- R5 Brand page: table of discovered domains (domain, first seen, source, latest level/score) with filters (level, new in the last 7 days) and a link to each result.
- R6 Review-request form with validation (email format, message ≤ 2000 chars) + CSRF-safe form (SameSite cookie + a hidden token).
- R7 Wording audit: no "fake/fraud/scam" anywhere in the UI.
- R7a Result page shows a fixed buyer safety tip in both languages, e.g. EN: "For cash on delivery, pay only when the parcel is at your door. Never send the COD amount in advance to a 'rider' on WhatsApp." (Roman Urdu app output version alongside.)
- R8 About page: method, 9 checks, limitations, safeguards, privacy note.

## 3. Tasks
1. `base.html`, `style.css` (Pico.css via CDN or a small hand-written CSS).
2. `index.html` + `POST /check` → redirect to `/result/{id}`.
3. `result.html` + language toggle.
4. Login/logout + an auth dependency.
5. `brands.html`, `brand_detail.html`, `admin_reviews.html`.
6. `review.html` + saving to the DB.
7. `about.html`.
8. Check on a phone screen (Chrome DevTools device mode) + a wording audit (`grep -ri "fake\|fraud\|scam" app/templates`).
9. Screenshots of every page → `docs/screenshots/`.

## 4. Implementation approach
Server-rendered pages calling the same orchestrator/queries as the API (no duplicated logic).

## 5. Files
`app/web/routes.py`, `app/templates/*.html`, `app/static/style.css`, `app/static/app.js`, `app/core/auth.py`, `tests/test_web.py`.

## 6. Dependencies
Phase 06.

## 7. Expected output
The full user journey works locally: check → result → review request; admin: login → brands → detail → reviews.

## 8. Risks
- The UI takes too long → keep the design minimal; the function matters more than looks.
- The long wait feels broken → a clear "Checking… this can take up to a minute" message.

## 9. Validation criteria
- All pages load with no errors; protected pages redirect to login when logged out.
- The language toggle switches all reasons and the disclaimer.
- The wording audit returns no matches (except inside code comments explaining the rule).
- Scraped text containing `<script>` is shown as plain text (XSS test).

## 10. Testing requirements
`test_web.py` (status codes, auth redirect, XSS escaping); a manual walkthrough checklist in TESTING_REPORT; 2 friends try it and give quick feedback.

## 11. Definition of Done
All criteria pass; screenshots saved; docs and tracker updated; pushed.
