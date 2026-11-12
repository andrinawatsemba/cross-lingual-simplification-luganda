---
doc: visual-style
status: approved
updated: 2026-11-12
---

# Soma — visual style

Deep navy backgrounds with gold line-art and soft teal glow, rounded elegant shapes, subtle paper grain. Palette: navy #0C2334 and #061626, cream #FCF3E0, copper brown #623C24, plus gold and teal (I will give exact values). Reading screens stay cream; navy, gold and teal are for headers, hero areas and cards. Everyday Ugandan life, respectful, modern, never stereotyped. No text inside any picture.

## Working values (provisional)

- Gold `#E2C485` and teal `#3FBFAF` are sampled from the supplied artwork. They are
  stand-ins until Andy gives the exact gold and teal values.
- The artwork files have no transparency. The logo has its own painted navy background
  and contains the letters "AI", so it is only placed on navy surfaces (top bar, welcome
  hero) and never directly on cream.
- Reading screens (lesson text) use cream with copper-brown type. Navy, gold and teal are
  reserved for the top bar, hero areas and cards.

## Rules the build follows

- No text baked into any picture. All wording is HTML text.
- Missing image files show a plain colour block, never a broken-image icon.
- Every picture has plain-English alt text except the favicon (decorative).
- Images are prepared by `src/prepare_visuals.py`; originals stay in `web/art-originals/`
  (local only, gitignored).
