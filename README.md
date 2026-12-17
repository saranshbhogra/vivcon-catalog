# Vivcon Catalogue (QR page)

Live: https://saranshbhogra.github.io/vivcon-catalog/

| File | What it is | Who changes it |
|---|---|---|
| index.html | The page | Claude |
| catalog.json | All products, codes, MRPs (made from the Catalogue tab of FINAL RATELIST) | Claude, on "catalogue updated" |
| config.json | WhatsApp number, form fields, CRM link | Claude |
| img/ | Product photos (backgrounds removed), named after the product | Claude |
| pdf/ | 4 series PDFs + full catalogue PDF | Claude |

Update flow: update Catalogue tab → tell Claude "catalogue updated" → Claude regenerates PDFs + catalog.json → pushes here → live in ~1 minute. Same link, same QR.

Later: website "Catalog" button → link to this page (or copy this folder to vivcon.co.in/catalog and leave a redirect here).
CRM: put the CRM endpoint in config.json → "crm_webhook"; every enquiry is also POSTed there.

## Tests
Front-end checks (5 screen sizes × 4 series, enquiry flow, WhatsApp message, salesman link, odd inputs, private mode, load failure):
```
python -m http.server 8765
python tests/test_catalog.py http://localhost:8765/
```
Needs `pip install playwright` and `playwright install chromium`. Run before every publish.
