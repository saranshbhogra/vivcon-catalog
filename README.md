# Vivcon catalogue (QR page)

Live: https://saranshbhogra.github.io/vivcon-catalog/

Buyers scan the stall QR, browse the four series, download PDFs, tick products and send the list on WhatsApp. The message carries a link that opens the same list for the sales team.

## Files
| Path | What it is |
|---|---|
| index.html | The page (one file, no build step) |
| sw.js | Offline copy of the page, data and photos |
| catalog.json | Products, codes and MRPs, made by the build |
| config.json | WhatsApp number, form fields, source tags, CRM webhook |
| img/, pdf/ | Product photos and the series PDFs, made by the build |
| tests/ | Browser tests and the cache-version check |

## Update after the Catalogue tab changes
1. Rebuild with the private repo vivcon-catalog-build, kept next to this folder (steps in its README). It writes catalog.json, img/ and pdf/ here.
2. Bump the cache name in `sw.js` (`const V = ...`), otherwise saved offline copies keep old data.
3. Run the tests below, commit and push. GitHub Pages is live about a minute later; same link, same QR.

## Tests
```
pip install playwright && playwright install chromium
python -m http.server 8765
python tests/test_catalog.py http://localhost:8765/
python tests/test_smoke.py http://localhost:8765/
python tests/test_features.py http://localhost:8765/
python tests/test_cache_version.py
```
All must pass before a push.

## Undo
`git revert <commit>` and push. Never force-push: the page is live.

## Later
Website "Catalog" button points here (or the folder moves to vivcon.co.in/catalog with a redirect left here). CRM: set `crm_webhook` in config.json and every enquiry is also posted there.
