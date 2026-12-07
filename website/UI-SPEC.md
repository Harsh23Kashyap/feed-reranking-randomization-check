# UI spec: reranked feeds and the randomization test

## Audience and job

A researcher in social computing or survey statistics who knows the Piccardi et al. paper, or could read it in an afternoon. The page has one job: show what the paper found, how closely the refit matched it, and whether the 2 post-experiment effects survive a p-value that uses only the random assignment. The application lets the reader pick one arm, see the evidence for that arm, compare the three p-values and download an evidence card that a bundled checker accepts.

## Visual direction from the research object

The outcome in the paper is the out-party feeling thermometer, a survey item read in degrees. The page borrows from the printed survey form: a quiet grey sheet, ruled answer lines, and one ink colour. The measured chart is drawn as a thermometer stem laid on its side, with the 0.05 line and the inconclusive band marked like graduations on the stem. Political red and blue are kept out of the page on purpose, so neither arm reads as a party.

- Product: a reading of one study and one added test, for researchers.
- Character: exact, unhurried, plain.
- World: a printed survey form and a lab thermometer.
- Moment: the thermometer-stem ruler in the application.
- Signature: the stem ruler, used once.

## Type pairing

- Headings: Baskerville (system on macOS), fallback Georgia, serif. Weight 400.
- Text and controls: Helvetica Neue, fallback Arial, sans-serif. Weights 400 and 500.
- Figures: Menlo, fallback ui-monospace, with tabular numerals for every p-value and count.
- Scale on a 16px base with steps 14, 16, 20, 25, 32 and 40px; line height 1.55 for text, 1.15 for headings.

## Palette with contrast

Ratios from `python3 -m prt contrast website/palette.json`:

| Role | Light | Dark | Ratio light / dark |
|---|---|---|---|
| Page | #f6f6f4 | #1c1a18 | |
| Raised surface | #ffffff | #262320 | |
| Body text | #1f1d1b | #ecebe8 | 15.53 / 14.55 |
| Muted text | #57534d | #b5b0a8 | 7.06 / 8.05 |
| Accent ink | #633d2a | #e0b08f | 8.7 / 8.9 |
| Ruler stem, ticks, control borders | #7c766e | #8f897f | 4.49 / 4.5 (ui) |

The accent is a dark survey-ink brown, claimed in the design registry at CIEDE2000 17.6 or more from the entries it is compared with. It marks the selected arm, the randomization marker on the ruler and the primary button, and nothing else. Hairlines use the body text colour at 10% opacity.

## Spacing

4px grid. Page edge 24px on phones, 32px from tablet up; section gap 48px; gaps inside a group 8 to 12px; raised panels padded 20px. Content column up to 72rem, text measure up to 40rem.

## Layout archetype

Survey form split. First screen: question and finding on the left (finding with denominators, the control result beside it, one saved example arm and one action), the application panel on the right. On phones the two stack, question first. Below, two labelled halves: "The paper" (aim, method in plain terms, what we reproduced and how close) and "Our study" (the extension, its result, checks, limits), then disclosures for methods, evidence and sources.

## Signature visualisation

The thermometer-stem ruler: a horizontal stem with graduations, a shaded inconclusive band (0.0479 to 0.0521), a solid line at 0.05, and three markers for the selected arm (randomization in accent ink, classical and HC3 in muted ink with distinct shapes: filled circle, open circle, open square). Labels sit next to each marker, so no colour legend is needed. Values come from `data.json`; the SVG carries a text description and the same values are listed in a table beside it.

## Control states

- Arm picker: two radio buttons styled as segmented choices, 44px tall, accent fill when selected, focus ring 3px in body text colour.
- Compare toggle: a checkbox that adds the other arm's markers to the ruler in muted ink.
- Show draws: a user-started playback that steps the three markers onto the stem one by one (3 steps, 600 ms), pausable, stops on hidden tabs, skipped under reduced motion (the button is hidden and the full ruler shows).
- Export: one primary button that downloads the evidence card JSON.
- Loading: status line with `aria-busy`; error: plain sentence and a Retry button.

## Motion

Only the playback above, plus a 120 ms colour change on hover. No load animation, no scroll effects.

## Copy tone

Plain sentences with denominators, sentence case, no exclamation marks, no hype. Every number on the page comes from `claims.json`. Headings name their own setting: a heading about the paper's analysis never holds a number from our test, and the reverse.

## References used

1. Piccardi et al., Science 2025, Figure 2 (coefficient plot by arm): informed showing both arms on one horizontal scale and keeping the arms in separate rows.
2. Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e): informed the quiet chrome, one accent, sentence-case labels, no gradients or glows, and one chart.
3. WCAG 2.2, success criteria 1.4.3 (contrast) and 1.4.10 (reflow): informed the declared palette ratios and the layout that holds at 200% and 250% text.
