# Rules for anyone changing this repo

The page is live on GitHub Pages; every push to main goes out within a minute.

1. Work on main only. Push only after the owner says "push". Never force-push, rewrite history or delete files without the owner's OK.
2. Read NOW.md first, then DECISIONS.md before changing behaviour. Don't undo a decision without the owner's OK.
3. Never change products, prices, PDFs, the WhatsApp number, source tags (NEP-DEC26) or the enquiry link format without the owner's OK.
4. Data comes only from the Catalogue tab via the private vivcon-catalog-build repo. Don't hand-edit catalog.json, img/ or pdf/. Never edit the FINAL RATELIST sheet.
5. Static site only: no frameworks, libraries or outside services.
6. Brand: navy #0c1343, off-white #f2f0ef (never pure white), bronze #c9a86a / #8a6a34. Series colours come from series_config.json in vivcon-catalog-build and apply only to the catalogue parts. Real logo only (img/logo.png).
7. Any change to site files bumps the cache name in sw.js. All tests in README pass before a push.
8. Finish: one line in logs/<YYYY-MM>.md, update NOW.md, lasting decisions in DECISIONS.md, commit with a short what + why message.

## Ponytail
On by default: the simplest code that works, fewest lines, reuse what exists. Off (careful and complete) for anything touching the enquiry message, the enquiry link, or data the CRM will import.

## Human style
Code: no doc blocks on simple functions, no checks for impossible cases, no single-use or duplicate helpers, no dead code. Match the file's style; don't reformat untouched lines. Short what or why comments are fine.
Text (UI, README, logs, commits): plain words, sentence-case headings, no emojis, no filler ("robust", "seamless", "moreover", "in summary"). Commits carry no Co-Authored-By or "Generated with" lines and no tool names.
