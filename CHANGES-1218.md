# Changes 18 Dec

## Tick bug (root cause)
The "+" and the tick were drawn as two separate pseudo-elements inside a grid. When a row was selected the empty "+" still took a grid cell, so the tick was pushed to the lower part of the circle. Now one pseudo-element draws the "+" (two thin bars) and turns into the tick when selected; the old tick layer is switched off. Tick measured centred within 2 px on phone and desktop.

## Changes
- Select control: 28 px circle in a 52 px wide cell (whole row stays tappable); tick in the series colour, untick on second tap.
- Readable series tones (WCAG AA): text in the series colour is darkened only as much as needed; labels on series bars switch to navy where white is too faint. Series colours themselves unchanged.
- Phone and desktop bar: one button "Enquire on WhatsApp (n)", hidden at 0.
- Tap, hover and keyboard focus states; rows work with Enter/Space and report checked/unchecked to screen readers.
- Headers read "MRP (Rs)" instead of "MRP (RS)"; empty MRP dashes stay grey.
- Remove buttons in the enquiry list have a bigger tap area; salesman-view photos load lazily.
- New tests/test_smoke.py (phone + desktop).

## Contrast (before -> after)
| Series | Text on page | Label on series bar |
|---|---|---|
| Lite | 10.69 -> 10.69 | 11.15 -> 11.15 |
| Classic | 2.19 -> 4.80 (#a16013) | 2.28 -> 7.74 (navy on orange) |
| Pro | 4.20 -> 4.60 (#e11b22) | 4.38 -> 4.79 (white on #e11b22) |
| Ultra | 16.88 -> 16.88 | 17.59 -> 17.59 |

## Tests
- tests/test_smoke.py: 54/54
- tests/test_catalog.py: 135/135

## Not changed
Products, prices, PDFs, WhatsApp number, NEP-DEC26 tag, selection link format.
