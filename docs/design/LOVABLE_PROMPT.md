# Lovable prompt (design reference for P07, D-35)

Paste everything below the line into Lovable. Lovable's output is a DESIGN REFERENCE only: the final code is rebuilt in `frontend/` (Jinja2 + CSS + vanilla JS) following the folder rule (D-34).

---

Build a polished, mobile-first web app called **TrustMirror**. Frontend only, with realistic mock data. No backend, no database, no Supabase, no authentication service, no external APIs.

## What TrustMirror is
TrustMirror is a final-year Computer Science project (BS CS, GC University Faisalabad, Pakistan). It is an AI multi-agent system that helps Pakistani online shoppers check a shop link BEFORE they pay. The user pastes any online shop link; the system returns a **0–100 risk score** with **evidence**, explained in **English and Roman Urdu**. It also scans daily for websites that copy 10 well-known Pakistani clothing brands (Khaadi, Sapphire, Gul Ahmed, J. Junaid Jamshed, Alkaram Studio, Limelight, Maria B, Bonanza Satrangi, Nishat Linen, Sana Safinaz) and shows them on a brand dashboard.

Behind the scenes, four AI agents work in order: **Discovery Agent** (finds copy domains) → **Domain Agent** (domain age, hidden owner) → **Content Agent** (reads the page: contact details, payment options, prices, return policy, reviews, social links; uses the Gemini LLM) → **Risk Judge** (transparent weighted formula) → **Explainer** (reasons in English + Roman Urdu).

Two kinds of risky shop are detected: (1) **brand copies** that use a famous brand's name on a non-official domain, and (2) **non-brand risky shops** (new shop, advance payment only, WhatsApp-only contact, 70% off everything).

## Audience and feel
- Main users: ordinary Pakistani buyers on cheap Android phones, many coming from Instagram/Facebook ads. Must be simple, calm and trustworthy, like a banking app, not alarming.
- Second user: a brand team viewing a dashboard on laptop or phone.
- Mobile-first: perfect at **360 px** width, no horizontal scroll, large paste box, all buttons at least **44 px** tall, then scale up nicely to desktop.

## Visual style
- Clean, modern, professional. White / very light grey background, deep trustworthy blue or teal as primary colour, generous spacing, rounded cards (12–16 px radius), soft shadows.
- Risk colours with text labels (never colour alone): **Low** = green, **Medium** = amber, **High** = red, **Verified official** = blue with a check badge, neutral grey for "not a shop" / "not enough data" / "site did not open" / "link not valid".
- Font: Inter (or similar clean sans-serif). Big, bold score number.
- A simple original logo: a shield combined with a mirror/reflection shape and the word "TrustMirror". Do NOT use any real brand logos or brand images anywhere.
- Subtle animations only (score counting up, progress steps). Light mode only.

## Strict wording rules (very important)
- NEVER use the words "fake", "scam" or "fraud" in the UI. Use "High risk", "Not the official site", "Copies the name of <Brand>".
- Every result shows this disclaimer, word for word:
  - EN: "This is an automated risk estimate based on public signals, not a legal judgment. Verify before paying."
  - Roman Urdu: "Yeh public signals par mabni automatic risk andaza hai, qanooni faisla nahi. Payment se pehle tasdeeq karein."
- Every mock result shows a small grey pill badge: **"Demo data"**.

## Language toggle
A clear **EN | Roman Urdu** toggle in the header. It switches all buyer-facing text (headings, buttons, reasons, disclaimer). Roman Urdu = Urdu written in English letters, e.g. "Link check karein", "Yeh site official nahi hai", "Sirf advance payment, cash on delivery nahi".

## Pages

### 1. Home ( / )
- Header: logo, EN | Roman Urdu toggle, menu (Home, How it works, About, Brand dashboard).
- Hero: headline "Check any online shop before you pay" / "Payment se pehle shop check karein". One-line subtitle.
- Large paste box (placeholder "Paste shop link, e.g. pksapphire.online") with a big primary button "Check" / "Check karein". A small "Paste" helper button for phones.
- Below the box, clickable **example chips** that run the mock checks: pksapphire.online, glowlawn-sale.shop, daraz.pk, sapphireonline.pk, wikipedia.org, newstylehub.pk, slowshop.pk, abc-xyz-123
- "How it works" section: 4 steps with icons (Discovery → Domain check → Website reading → Risk score + reasons).
- "What we check" grid: the 9 checks with one-line descriptions.
- Trust section: "No login needed", "Free", "Explains every score", "Roman Urdu support".
- Footer: disclaimer, About, "Request review" for shop owners, "Final Year Project, BS Computer Science".

### 2. Checking screen (loading state)
After pressing Check, show animated progress steps for about 3 seconds: "Checking link…" → "Domain check…" → "Reading website…" → "Calculating score…". Each step gets a tick when done.

### 3. Result page ( /result/:id )
Order on phone (top to bottom):
1. Checked domain + "Demo data" badge + checked time.
2. **Score card**: a big circular gauge (0–100) with the number, level label (Low / Medium / High) in its colour, one-line summary.
3. **Official site card** (only for brand copies): "This site uses the name of Sapphire but is not the official site. Official site: sapphireonline.pk" with a button.
4. **Reasons cards**: one card per risky signal, icon + short sentence + evidence line in small grey text (e.g. "Registered: 30 Apr 2026 (WHOIS)"). Language follows the toggle.
5. **Breakdown table (collapsible, closed by default)**: columns Check | Found | Signal | Weight | Points. Signal shows 0 / 0.5 / 1 / Unknown / N/A as small pills. Below the table show the formula and the calculation, e.g. "Risk = 100 × Σ(w·s) ÷ Σw = 100 × 65 ÷ 75 = 87". Note: "Unknown and N/A checks are left out and never count as risky."
6. Disclaimer box.
7. Buttons: "Check another link", "Share result", and a small link "Are you the shop owner? Request review".

### 4. Result states (all must be designed)
- **scored** (normal result above)
- **official**: big blue check, "Verified official site of Sapphire", Low, no warnings.
- **not_a_shop**: grey, "This does not look like an online shop" / "Yeh online shop nahi lagti", no score.
- **not_enough_data**: grey, "Not enough data to judge", list of the checks that did work.
- **unreachable**: grey, "The site did not open" / "Site nahi khuli", show domain checks only.
- **invalid_url**: "This link is not valid" / "Link sahi nahi hai", with a "Try again" button.

### 5. Request review form ( /review/:id )
For shop owners: domain (pre-filled), name, email, message (max 2000 characters with counter), Submit button, then a success message "Your request was received. A person will review it."

### 6. About ( /about )
Short sections: the problem (online shopping risk in Pakistan), how TrustMirror works (4 agents diagram), the 9 checks and weights table, the formula, limitations (no social media scraping, some .pk domains hide WHOIS data, small dataset), and safeguards (risk wording, evidence, disclaimer, a human makes the final decision).

### 7. Demo login ( /login )
Simple card: email + password + "Login" (mock: any input logs in). Note "Demo access for brand teams".

### 8. Brand dashboard ( /brands ) and brand detail ( /brands/:brand )
- Overview: 10 brand cards in a grid (brand name as text only, no logos). Each card: official domain, number of copy sites found, counts by level (High / Medium / Low), "last scan: today 2:00 AM".
- Top stats row: "Sites found", "High risk", "New this week", "Alerts sent".
- Brand detail: a table of discovered sites (Domain | Found by | First seen | Score | Level | Status). "Found by" values: Keyword generator, dnstwist, crt.sh. Filters: level, source, date. On phone, the table scrolls horizontally INSIDE its card (the page itself never scrolls sideways).
- Clicking a row opens that site's result page.

### 9. PWA feel
Add a web app manifest and an "Add to Home Screen" hint on mobile. Show a mock "Shared from Instagram" banner when the URL has ?shared=1, with the shared link pre-filled in the paste box (simulating the Android "Share → TrustMirror" target).

## Mock data (keep it in ONE file, e.g. mockData, with a single function checkUrl(url) that returns the result object, so a real API can replace it later)
Result object shape:
`{ state, domain, score, level, brand, official_link, breakdown: [{check, value_found, signal, weight, points}], reasons_en: [], reasons_ur: [], disclaimer_en, disclaimer_ur, checked_at, demo: true }`

The 9 checks and weights: Domain age 20, Owner hidden 10, Brand name 20, Contact 10, Payment 15, Price 10, Return policy 5, Reviews 5, Social links 5. Points = weight × signal. Unknown / N/A rows have no points and are left out of Σw.

Use exactly these mock results (numbers are already correct, do not change them):

1. **pksapphire.online** → state scored, **87, High**, brand Sapphire, official_link sapphireonline.pk.
   Domain age: "Registered 30 Apr 2026 (~7 months)" signal 0.5, 10/20 · Owner: "Hidden (privacy service)" 1, 10/10 · Brand name: "Calls itself 'Sapphire Official'" 1, 20/20 · Contact: "Only a Gmail address, no phone or address" 1, 10/10 · Payment: "Could not read" Unknown · Price: "Flat 50% OFF" 1, 10/10 · Return policy: Unknown · Reviews: Unknown · Social links: "Links are empty (#)" 1, 5/5. Calculation: 100 × 65 ÷ 75 = 87.
2. **glowlawn-sale.shop** (non-brand shop) → scored, **100, High**, brand N/A, no official link.
   Domain age: "Registered 2 months ago" 1, 20/20 · Owner: hidden 1, 10/10 · Brand: "No brand claimed" N/A · Contact: "WhatsApp number only" 1, 10/10 · Payment: "Advance only via JazzCash/EasyPaisa, no COD" 1, 15/15 · Price: "70% off on all items" 1, 10/10 · Return policy: "Not found" 1, 5/5 · Reviews: "Identical 5-star reviews by 'Sarah M.'" 1, 5/5 · Social: "Empty links" 1, 5/5. Calculation: 100 × 80 ÷ 80 = 100.
3. **daraz.pk** → scored, **13, Low**, brand N/A.
   Domain age: "Over 10 years" 0 · Owner: "Visible" 0 · Brand: N/A · Contact: "Phone, email and address" 0 · Payment: "Cash on delivery available" 0 · Price: "Max discount 55% (sale)" 1, 10/10 · Return policy: "Found" 0 · Reviews: "Normal mix" 0 · Social: "Own official accounts" 0. Calculation: 100 × 10 ÷ 80 = 12.5 → 13.
4. **sapphireonline.pk** → state official, Low, "Verified official site of Sapphire".
5. **wikipedia.org** → not_a_shop.
6. **newstylehub.pk** → not_enough_data (only 3 checks known: Domain age "Registered 8 months ago" 0.5, Owner "Hidden" 1, Contact "Phone only, no address" 0.5; the other 6 are Unknown, and fewer than 4 known checks means no score).
7. **slowshop.pk** → unreachable (Domain age "Registered 3 weeks ago", Owner hidden shown as domain-only info).
8. Anything that is not a valid domain (e.g. "abc-xyz-123") → invalid_url. Any other valid domain → not_enough_data.

Reasons examples (EN / Roman Urdu):
- "The website domain is new (registered 30 Apr 2026)." / "Is website ka domain naya hai (30 Apr 2026)."
- "It uses the name of Sapphire but is not the official site." / "Yeh Sapphire ka naam istemal karti hai lekin official site nahi hai."
- "Only advance payment, no cash on delivery." / "Sirf advance payment, cash on delivery nahi."
- "Contact details are limited (no phone or address)." / "Rabta ki maloomat kam hain (phone ya pata nahi)."

Dashboard mock data: for each of the 10 brands, 2–5 discovered sites with plausible scores and levels (most High, some Medium, a few Low), sources from Keyword generator / dnstwist / crt.sh, first-seen dates in Nov–Dec 2026. Example rows for Sapphire: pksapphire.online (87 High, Keyword generator), sapphirepk.online (79 High, Keyword generator), sapphiree.shop (64 High, dnstwist). Khaadi: khaadionline.store (82 High, Keyword generator).

## Quality checklist
- Works perfectly at 360 px, 768 px and 1280 px.
- Accessible: good contrast, focus states, labels on inputs, colour never the only signal.
- Every screen and every result state above is reachable from the example chips or the menu.
- Clean, reusable components (Header, ScoreGauge, ReasonCard, BreakdownTable, StateCard, BrandCard, SitesTable, Disclaimer, LanguageToggle).
