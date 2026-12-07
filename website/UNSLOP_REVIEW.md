# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e). Screenshots looked at as images: 3 of 3 allowed (qa/screenshots/desktop-home.png, phone-text-250.png, tablet-text-200.png), from the second QA run.

## Signs found and fixed

- Charts: the three markers for one arm sat on one stem within a few pixels of each other (p-values 0.0343, 0.0349 and 0.0345 on a scale that ran from 0.03 to 0.055), so they read as one smudge. Fix: one stem per method with its own text label, and a narrower scale (0.033 to 0.054). QA rerun after the fix passed 40 of 40 checks.
- Type: automatic hyphenation split words in body text ("atti-tudes", "partici-pants"). Fix: `hyphens: manual` for paragraphs, list items and values.
- Enlarged text (first QA run): at 250% on a phone the arm picker overflowed and the h1 and panel heading squeezed into narrow columns; a visually hidden status line was flagged as a narrow column. Fix: wrapping arm buttons, heading sizes and panel padding capped by viewport width, status line hidden after load.

## Signs checked and absent

- Surfaces and color: no gradients, glows, blobs or glass; one neutral grey page and one raised white panel; one accent (#633d2a) on the selected arm, the randomization marker and the two primary actions.
- Type: headings at weight 400, no uppercase tracked labels, figures in one monospace face with tabular numerals.
- Icons: no emoji and no icon set; the method key uses the same marker shapes as the chart.
- Copy: no exclamation marks, no hype words, no greeting headline; the headline is the study's own question.
- Components: one chart, no badges, no pill-shaped everything (radius 6px on controls, 8px on the panel).
- Motion: only the user-started 3-step marker playback and a 120 ms colour change on hover.

## Not verified

- The redrawn ruler from the third QA run was not opened as an image, because the 3-screenshot limit was already used. Its geometry was checked in code only: the randomization marker for Reduced sits at x = 162 of 640 and the band starts at x = 476.
- The dark scheme passed axe (qa/axe/desktop-dark.json) but its screenshot was not viewed.
