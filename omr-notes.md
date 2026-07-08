# OMR state of the Kitson extraction (for Pedro's review)

Extraction: `/home/flux/projects/book-extraction/output/kitson`
(295 MusicXML files in `mxl/`, text in `NN-chNN-*.md`, page images in `img/`;
PDF page number ≈ printed page + 3).

Assessed 2026-07-07. **Text: good** — usual OCR slips (e.g. the ch. I interval
table on p. 8 drops the "major sixth" line), all correctable from theory.
**OMR: unreliable** — every file parses in music21, but spot-checks against
the page images show wrong pitches, spurious fermatas/ties, and missing
notes (e.g. `_page_15_Picture_6` renders Ex. 10's I–IV–V triads with wrong
chords + a phantom fermata; `_page_21_Figure_8` mangles Ex. 32's cadences).

## Course strategy (agreed with Pedro)

Build lessons and exercises **from the text + our own reconstruction** —
Kitson's examples are short idioms (2–6 chords) that the generators and
scenes can produce exactly. OMR MusicXML is used only if we want a verbatim
long quotation, and each such file gets reviewed first. The appendix
(printed pp. ~103–108, melodies/basses for harmonization) is the one part
where fixed OMR would really pay off — those could feed given-melody
exercises for modules 02-15.

## Review priority (agreed 2026-07-07)

Do NOT fix all 296 files. In order of value:

1. ~~**The appendix**~~ — **done (Pedro, 2026-07-07)**: all five appendix
   figures fixed (`_page_126_Picture_4/6/10`, `_page_127_Picture_4/6` —
   the accented-passing-note discussion in minor). The remaining three
   appendix references (`_page_128/129/131_Picture_0`) are blank images —
   nothing to recover. So the appendix is NOT a melody collection; the
   given-melody exercises will be generated, not quoted.
2. **Figures flagged here per module** as course work reaches them —
   fix on demand.
3. Everything else: skip; lessons reconstruct the short idiom examples
   programmatically.

## Files needing review before any use

Empty (parse but contain zero notes):

- ~~`_page_18_Picture_6`, `_page_18_Picture_8`~~ — ch. II §9, **fixed by
  Pedro 2026-07-07**, verified against the page images; module 02 engraves
  them as `modules/02-primary-triads/examples/ex19-soprano-c.musicxml` /
  `ex20-soprano-g.musicxml`.
- ~~`_page_33_Picture_2`~~ — ch. IV, **fixed by Pedro 2026-07-07**; module 04
  engraves it as `modules/04-supertonic-submediant/examples/ex-iia-va-fifth.musicxml`
  (the allowed ii→V exposed fifth).
- ~~appendix figures~~ — **fixed by Pedro 2026-07-07**, see above; module 11 now engraves them as
  `modules/11-accented-passing-notes/examples/appendix-melody.musicxml` /
  `appendix-gsharp.musicxml`.
- `_page_65_Picture_5` — ch. VIII
- `_page_81_Picture_2` — ch. X
- `_page_91_Figure_8` — ch. XII
- `_page_106_Picture_3`, `_page_106_Picture_5` — ch. XIII
- `_page_124_Picture_4` — ch. XV
- `_page_126_Picture_10` — appendix

Suspiciously sparse (≤2 notes — likely truncated):

- `_page_11_Figure_8`, `_page_15_Picture_3`, `_page_17_Figure_5`,
  `_page_33_Figure_4`, `_page_36_Picture_3`, `_page_99_Picture_10`

Confirmed-wrong spot checks (pitch/rhythm errors vs. the page image) — NOT
needed by the course (modules 01-02 reconstruct them), fix only if convenient:

- `_page_15_Picture_6` (Ex. 10 — primary triads; reconstructed in
  ThePrimaryTriads)
- `_page_21_Figure_8` (Ex. 32 — perfect cadences; reconstructed in
  TheThreeCadences)

This list grows as modules touch more figures; entries get checked off once
fixed or reconstructed.
