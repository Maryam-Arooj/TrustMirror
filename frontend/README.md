# frontend/

Everything the user sees (D-34, D-35): `templates/` (Jinja2 HTML), `static/css/app.css`, `static/js/app.js`,
`static/js/sw.js` (service worker), `static/manifest.webmanifest` (PWA + Android share target), `static/icons/`,
`static/vendor/` (self-hosted fonts and icons, so the demo works without internet), `i18n/strings.json` (EN + Roman Urdu text).
No Python code here. The backend only sends data; this folder decides how it looks.

Design: "Ink and Paper" colour scheme, design option 2 "Bold verdict" (chosen 13 Dec 2026). Mobile-first: 360 px phone, then tablet (720 px) and laptop (1000 px).

Icons: `vendor/icons.css` contains only the Tabler icons the templates use (subset). If you add a new `ti-...` icon, the subset must be rebuilt (ask Claude), otherwise the new icon shows as a blank square.
