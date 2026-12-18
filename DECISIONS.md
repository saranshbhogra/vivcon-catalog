# Decisions

- 2026-12-17: One static page on GitHub Pages, data from catalog.json; enquiries go to WhatsApp 919971714971, no backend.
- 2026-12-17: Enquiry link format `?e=<codes>&n=&c=&s=` opens the salesman view; long lists fall back to codes only (message limit 1800 characters).
- 2026-12-17: Source tag from the QR (`?src=NEP-DEC26`) rides along in the message and link. Name + City form with a Skip button.
- 2026-12-18: Series colours from the print CMYK and packaging (Lite #003d6c, Classic #ff6600, Pro #ed1c24, Ultra #111a21 + cyan). Used only on catalogue parts and PDFs; the home page keeps the website theme.
- 2026-12-18: Text in a series colour is darkened only when contrast is under 3:1; the fill stays the true colour. Classic uses black on orange.
- 2026-12-18: Select control is one pseudo-element (plus, then tick); keep it that way, two layers broke the centring.
- 2026-12-18: Quantity (boxes) and business type are dropdowns. The link adds `&q=` (per code) and `&t=`. No salesperson tag.
- 2026-12-18: Language switch English / Nepali / Hindi for screen text, categories and headings only. Product data and the WhatsApp message stay English.
- 2026-12-18: Offline: network first for HTML/JSON, photos saved on install, PDFs saved when opened. Cache name bumped on every publish.
- 2026-12-18: Series pages: banner in the series colour with a diagonal cut in the second colour and the first product photo; feature strip with four icons; thin category bars in the second colour; certification row at the end. Product cards, the select control, tones and the home page unchanged.
- 2026-12-18: Work on main only; other branches deleted. Screenshots and work notes stay out of this repo.
