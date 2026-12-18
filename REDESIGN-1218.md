# Series page redesign (18 Dec 2026)

## What changed
- Series banner (`#sv .shero`): flat series colour block from `catalog.json`, single bold diagonal cut in `accent2`, `"Miniature Circuit Breaker"` subtitle, large series title (`LITE`, `CLASSIC`, `PRO`, `ULTRA` + `Series`), and the series' first product photo on the right.
- Feature strip (`.sfeat`): off-white (`#fbfaf9`) band directly under the banner with 4 inline SVG line icons (1.8px stroke) for Instant Tripping, Finger Proof, Fire Retardant, and On & Off Indicators.
- Category bars (`.bar`, `.b1`, `.b2`): thin second-colour (`accent2`) band with category name and WCAG-checked contrast text, paired with product count in the series tone.
- End-of-series certification row (`.certs`): text badges for `ISI`, `RoHS`, `ISO 9001:2015`, and `Made in India`.
- Product cards, round +/tick controls, contrast helper (`tones`/`toneVars`), home page, and enquiry view kept intact.

## Test results
- `tests/test_smoke.py http://localhost:8765/`: 54/54 passed
- `tests/test_catalog.py http://localhost:8765/`: 135/135 passed
- Screenshots saved in `screens-redesign/` at `390x844` and `1280x800` for `home`, `lite`, `classic`, `pro`, and `ultra`.
