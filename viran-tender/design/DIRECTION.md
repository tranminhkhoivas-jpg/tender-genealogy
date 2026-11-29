# Design direction: the registry file (vdesign, Sun 29 Nov 2026)

**Concept in one sentence:** every tender has a birth record, so the page is a registry file: each tender is filed next to the earlier public record it came from, both dates are stamped, and the gap between them is measured on one ruler.

Not this any more: navy header, cream paper, amber accent, Georgia, shadowed cards, big-number tiles (the look the user called AI slop).

## Colour (light only, two stamp inks)
| Token | Hex | Used for |
|---|---|---|
| paper | `#f2f3ee` | page ground (cool ledger paper) |
| sheet | `#fcfcfa` | record slips, footer |
| ink | `#14161a` | text, rules, headings |
| soft | `#474c55` | secondary text (8:1 on paper) |
| rule | `#c5c8be` | hairlines |
| **blue** `#1b3db0` | stamp-pad blue | the earlier record: the signal, the head start, links |
| **red** `#c0281a` | stamp red | the tender or contract: day 0, what everyone else waits for |

Blue always means "public earlier", red always means "the purchase". No gradients, no shadows, no rounded cards, no dark surfaces.

## Type
- Display and numbers: **Bodoni Moda** (600, italic for the word "Genealogy" and for the rules). The official-gazette voice. Fallback: Bodoni MT, Didot, Georgia.
- Text: **Public Sans** 18px/1.6. Fallback: Segoe UI.
- Stamps, IDs, hashes, ruler scales: **IBM Plex Mono** (only where the content is a code, a date stamp or a measurement). Fallback: Consolas.
- Loaded from Google Fonts; the page stays readable offline with the fallbacks.

## Layout
- Sticky top bar with the five panels (gazette double rule under it); keys 1 to 5 jump to a panel; the current panel is underlined in red.
- First screen: title, the one-sentence idea, and the head-start chart: three blue bars that all end at the red day-0 line (Italy 207 days, Poland 49, Greece 13). Each bar links to its panel.
- Each panel: heading and claim on the left (7 of 12 columns), the key figures as a ruled list on the right (5 columns), then the record slip full width, then the rule in Bodoni italic.
- A thin vertical line runs down the left margin through numbered nodes 1 to 5: the line of descent.
- Under 900px everything is one column and the gap ruler turns vertical.

## Signature component: the measured gap
Start date as a blue stamp, end date as a red stamp, between them a blue dimension line whose length is the number of days on a shared 0 to 250 day ruler, with the day count written over it. Same ruler for every case, so 201 days looks longer than 87 days.

## Motion
One moment only: after the first scroll, each gap line draws from the blue stamp to the red stamp as its record enters the screen. Nothing animates on load (static screenshots are always complete). Off under `prefers-reduced-motion`.

## References (design/ref-*.png, ideas only, nothing copied)
- `ref-1-pudding.png` pudding.cool: one visual idea carries the story; type does the work, not chrome.
- `ref-2-ted.png` TED notice page: the audience's own world: notice numbers, dated fields, ruled forms. We borrow the form logic, not the look.
- `ref-3-gov.png` GOV.UK publications: plain rules, strong black type, no decoration; trust through restraint.
- `ref-4-ourworldindata.png` Our World in Data: charts with a labelled axis and a source next to every number.

## For the video and slides (vpolish)
Background `#f2f3ee`, text `#14161a`, earlier record / signal `#1b3db0`, tender / day 0 `#c0281a`, hairlines `#c5c8be`. Headlines and numbers Bodoni Moda 600, text Public Sans, dates and codes IBM Plex Mono in uppercase inside a 2px outlined stamp, tilted about 1.5 degrees.

## Files
`design/site.css` and `design/site.js` are the source; `src/demo_page.py` inlines them into `out/demo.html`. `src/cover.py` uses the same tokens for `out/cover.png`. `design/PRODUCT.md` is the product context the direction was derived from.
