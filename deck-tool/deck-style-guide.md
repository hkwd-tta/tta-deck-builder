# TTA Deck Style Guide — Implementation Detail

> **Brand source of truth:** `../design.md`.
> This file contains **deck-specific implementation detail only** — exact cm dimensions, slide-type construction rules, footer patterns, and grid maths used by `generate_deck.py`.
>
> Anything about colour, typography, voice, logo, photography, or general layout principles lives in `design.md`. If the two files disagree, `design.md` wins.

> ✓ **`generate_deck.py` is in sync with `design.md` v1.0 (2026-05-08).** Updated 2026-05-08:
>
> - Headline-pair order flipped: Poppins Bold line 1 (no closing dot) + Kaisei Decol line 2 closed by a Poppins-Bold blue full stop (`#2B35F5`)
> - Type-scale constants updated: `FS_COVER` 60, `FS_SECTION` 48, `FS_CALLOUT` 36, `FS_BODY` 10, `FS_EYEBROW` 8, `FS_FOOTER` 5
> - Letter-spacing applied via XML `spc` attribute: eyebrows 0.16em (spc=128 at 8pt), footers 0.14em (spc=70 at 5pt)
> - Stats slides intentionally NOT updated with the brand-mark dot — they keep the existing Poppins-stat + Kaisei-context treatment without a closing period (treated as a specialised oversized slide, not a standard headline pair)
> - PARSE_SYSTEM prompt rewritten so the brief parser emits `headline` as Poppins Bold (punchy) and `subline` as Kaisei Decol (elegant), matching the new line order
>
> A sample deck has been verified at `~/Desktop/TTA_Test_Deck_2026.pptx`.

---

## 1. Slide canvas

### Dimensions
- **25.4 × 14.29 cm** (widescreen 16:9)
- Slightly narrower than standard Google Slides (33.867 cm wide) — content is scaled proportionally
- Do not change these dimensions

### Margins
- Left: **1.0 cm**
- Right: **1.2 cm**
- Top (content area): **1.3 cm** below eyebrow
- Bottom (above footer): **0.9 cm**

### Logo placement (cover & section dividers only)
- `left = 0.5 cm, top = 0.4 cm, width = 1.6 cm`
- Black on light slides (`logo-black.png`), white on dark slides (`logo-white.png`)
- Logo does **not** appear on content / callout / table / closing slides

### Footer (content / callout dark / stats / table slides)
- Three-part, **5pt** Poppins, ALL CAPS, letter-spacing `0.14em`
- **Left:** `CLIENT × THE THOUGHTFUL AGENCY`
- **Centre:** `YEAR`
- **Right:** `DECK LABEL` (e.g. `PITCH DECK`, `REVENUE GROWTH PLAN`)
- Footer y = 13.45 cm, height 0.60 cm

### Eyebrow zone
- `eyebrow_y = 0.55 cm, eyebrow_h = 0.45 cm`
- **8pt** Poppins Bold, ALL CAPS, **letter-spacing `0.16em`**
- First word in `#2B35F5` blue bold; second word in regular black/white (see `design.md` §5)

---

## 2. Grid system (cm, used by `generate_deck.py`)

Two heading-pair heights because column width determines wrap risk:

| Key | Value | Meaning |
|---|---|---|
| `eyebrow_y` | 0.55 | Eyebrow top |
| `eyebrow_h` | 0.45 | Eyebrow height |
| `head_y` | 1.25 | Heading-pair top (both narrow and wide layouts start here) |
| `head_h` | 3.80 | Narrow-column heading pair (split / table left panel). 28pt Kaisei in ≤12 cm wraps to 2 lines → ~2.4 cm headline + 1.2 cm subline + 0.2 cm gap |
| `head_h_wide` | 2.60 | Full-width heading pair (cards, 2×2, list). 28pt rarely wraps at 23.8 cm → 1 line + 1 line + gap |
| `content_y` | 5.30 | First row of body/blocks below narrow heading (1.25 + 3.80 + 0.25 gap) |
| `content_h` | 7.95 | Body height to footer minus 0.20 |
| `card_y` | 4.10 | Cards row below wide heading (1.25 + 2.60 + 0.25 gap) |
| `card_h` | 9.15 | Card height to footer minus 0.20 |
| `footer_y` | 13.45 | Footer top |
| `footer_h` | 0.60 | Footer height |

Card / box internal padding: **0.28 cm** on all sides.

---

## 3. Slide types

> The script supports **21 slide types** total — 20 brand-locked templates (3.1–3.19, plus image-third / half / data variants) and one Mode-C-only fallback (3.20 `freeform`). Freeform exists solely to preserve source content from `extract_pptx.py` that doesn't fit any other template; it must never be used when authoring a new deck from scratch.


Twenty slide types are supported by `generate_deck.py`.

**Original 12:**
`cover`, `section`, `callout_dark`, `callout_light`, `content_split`, `content_3col`, `content_4col`, `content_2x2`, `content_list`, `stats`, `table`, `closing`.

**Added May 2026 (§3.12–3.19 below):**
`image_right_third`, `image_left_third`, `content_right_half`, `content_left_half`, `full_page_data`, `timeline`, `block_list`, `our_team`.

### 3.1 Cover
**Opening slide of every deck.**

- Background: `#141414`
- Logo: top-left, white
- Year: top-right, 10pt Kaisei Decol, white
- Title: bottom-left, **60pt** Poppins Bold, white, ALL CAPS
- Subtitle (client name): below title, 12pt Kaisei Decol, white
- **No footer**

Content rules: title = deck name, not a tagline. Client name directly below.

---

### 3.2 Section divider
**Opens a new major section.**

- Background: `#F5F5F3` off-white
- Logo: top-left, black
- Title: bottom-left, **48pt** Poppins Bold, black, ALL CAPS
- Optional descriptor: 10pt Poppins Regular below title
- **No footer**

Content rules: 1–3 words. Maximum one per four content slides.

---

### 3.3 Callout dark
**Key insights, data points, bold statements.**

- Background: `#141414`
- Eyebrow: top-left
- Statement: **36pt** — line 1 **Poppins Bold** (no closing dot), line 2 **Kaisei Decol Regular + blue full stop** (the dot itself in Poppins Bold weight)
- **Footer present**

Content rules: one idea per slide. Provable or debatable. No bullet lists.

---

### 3.4 Callout light
**Brand positioning, agency philosophy, "why us".**

- Background: `#F5F5F3`
- Same typographic pattern as callout dark, black text
- **No footer** — flow-breaking moment, not a data slide

---

### 3.5 Content split
**Default content slide.** Left = headline + context; right = 2–3 evidence blocks.

- Background: white
- Left panel `0.8–11 cm`: eyebrow + **Poppins Bold line 1** (no dot) + **Kaisei Decol line 2 + blue full stop** (the dot itself in Poppins Bold weight) + body
- Right panel `12–24.4 cm`: 2–3 blocks
- **Footer present**

Right-block structure:
```
Heading in Poppins Bold 14pt                  ← What happened
TAKEAWAY: Body in Poppins Regular 10pt        ← Why it matters
```

---

### 3.6 Content cards (3-col / 4-col)
**Numbered pillars, sequential steps, service offerings, feature comparisons.**

- Background: white
- Wide heading pair at top
- 3 or 4 equal-width cards in `#EBEBEB` card grey
- Each card: number (greyed) → Kaisei Decol heading → blue label + body

Card structure:
```
01
Section content heading here     ← Kaisei Decol 18pt
OPPORTUNITY: Explain what the    ← Blue 9pt bold label + 10pt regular body
opportunity is.
```

---

### 3.7 Content 2×2
**4-item frameworks, quadrant thinking, 2×2 matrices, quarterly plans.**

- Wide heading pair at top
- 4 boxes in 2×2, each `#EBEBEB` card grey
- Box: Poppins Bold heading + body

---

### 3.8 Content list
**Weekly/monthly breakdowns, process flows, parallel workstreams.**

- Background: white
- 4 columns with independent headings and bullet lists
- Matches the "Test. Learn. Scale. Repeat." weekly breakdown layout

---

### 3.9 Stats
**One oversized metric anchoring the slide.**

- Background: `#141414`
- Stat: 44pt Poppins Bold, white (e.g. "42% lower")
- Context: 44pt Kaisei Decol, white (e.g. "than industry benchmark")
- **Footer present**

Content rules: one stat. Context line gives benchmark or period.

---

### 3.10 Table
**Campaign plans, budget breakdowns, channel performance.**

- Background: white
- Left panel: heading pair + explanatory body
- Right panel: table with `#1A1A1A` header row (white text, 9pt bold caps) and alternating `#F7F7F7` / `#FFFFFF` rows
- **Footer present**

---

### 3.11 Closing
**Final slide — every deck ends here.**

- Background: `#141414`
- Centred layout
- Intro line: 32pt Kaisei Decol white (e.g. "Next Steps")
- Action items: 32pt Poppins Bold white, one per line, each ending with a period
- Tagline: 10pt Poppins, ALL CAPS, last word bolded (e.g. `LET'S MAKE IT THOUGHTFUL`)
- **No footer**

---

### 3.12 Image right third
**Feature spotlight with one strong supporting image.**

- Background: white
- **Text column:** `0.8 → 15.54 cm` (14.74 cm wide). Eyebrow + narrow heading pair + body
- **Image panel:** `16.51 × 0 → 25.4 × 14.29 cm` (8.91 × 14.29 cm, full bleed right ⅓)
- Image supplied via optional `image_path`; placeholder rectangle (`#F3F3F3`) renders if absent
- **Footer present**

Content rules: heading + 1 short paragraph. The image carries equal narrative weight.

---

### 3.13 Image left third
**Mirror of image_right_third.** Image fills left ⅓ (`0 → 8.91 cm`, full bleed); text column at `9.86 → 24.6 cm`. Eyebrow stays in the top-left of the text column.

---

### 3.14 Content right half
**Hero visual paired with text — for screenshots, dashboards, charts, big product imagery.**

- Background: white
- **Text column:** `0.8 → 11.74 cm` (10.94 cm wide). Eyebrow + narrow heading pair + body
- **Content panel:** `12.7 × 0 → 25.4 × 14.29 cm` (12.72 × 14.29 cm, full bleed right half)
- Optional `image_path`; placeholder otherwise
- **Footer present**

Use when the visual deserves equal weight to the copy — busier than image_right_third's ⅓ band.

---

### 3.15 Content left half
**Mirror of content_right_half.** Panel fills left half; text right.

---

### 3.16 Full page data
**Full-bleed chart, dashboard, diagram, or large data viz.**

- Background: white
- Eyebrow top-left
- **Single-line headline** at `0.8 × 1.25 cm`, width 23.8 cm, height 1.4 cm — **Poppins Bold 28pt only**. No Kaisei subline, no blue full stop, no heading pair. This is the only content slide type that uses a one-line headline. The `subline` field, if supplied, is silently ignored.
- **Content panel:** `0.8 × 2.81 cm`, 23.8 × 10.21 cm (full content width)
- Accepts either `image_path` (image inserted full bleed) OR `table` (data table rendered inside the panel — same shape as the `table` slide type) OR neither (placeholder)
- **Footer present**

Use for: full-page screenshot of a dashboard, complex flow diagram, KPI table that needs the whole slide.

---

### 3.17 Timeline
**Process steps, phased rollouts, quarterly roadmaps.**

- Background: white
- Eyebrow top-left
- Wide heading pair (full content width)
- Optional `subheading` line at y ≈ 3.80 (**Poppins Regular, 10pt**)
- **Horizontal blue line** at y = 5.28 cm spanning the content width, **1pt `#2B35F5`**
- **Blue circle markers** (`0.34 × 0.34 cm` ovals) centred above each card
- **3–5 numbered cards** below at y = 6.35 cm, height 5.31 cm. Card width recalculates to fill the row evenly with 0.27 cm gaps
- Each card: `01` blue eyebrow → Kaisei subheading → body line and/or bullets
- **Footer present**

Content rules: 3–5 items max. Slide-level `subheading` ≤10 words. Each item `subheading` 2–5 words. Body max 20 words or up to 3 bullets.

---

### 3.18 Block list
**Principles, value props, manifesto items — short labelled statements stacked vertically.**

- Background: white
- Wide heading pair top
- Optional `subheading` line at y ≈ 3.80 (**Poppins Regular, 10pt**, left-half width)
- **2–4 grey blocks** stacked on the **left half only**: `x = 0.93 cm, w = 12.69 cm`, height 1.97 cm each, 0.25 cm gap
- Right half intentionally empty for breathing room — do not fill it
- Each block: SUBHEADING (blue eyebrow style, 8pt bold all-caps) + body line (10pt regular)
- **Footer present**

Content rules: Slide-level `subheading` ≤10 words. Block SUBHEADING is 2–4 words. Body max 18 words — one statement per block.

---

### 3.19 Our team
**Team intros, capability summaries, credentials.**

- Background: white
- Wide heading pair top
- Optional `subheading` line at y ≈ 3.80 (**Poppins Regular, 10pt**, full content width)
- **Two grey panels** side by side, each `11.65 × 8.42 cm` starting at y = 4.59 cm. Left at x = 0.93, right at x = 12.95.
- **Panel padding** is **`0.69 cm` on top, left, and right (uniform)**. Bottom padding is content-dependent — rows pack from the top using a fixed `1.25 cm` row height; whatever space remains below the last row is left as natural breathing room.
- **Left panel:** blue panel label (default `CORE TEAM`, override with `left_label`) sits at the top inset by 0.69 cm; below it, a list of up to 5 team rows. Each row carries:
  - An auto-generated initials avatar (blue circle, `0.83 × 0.82 cm`, **7pt Poppins Bold** white initials) **top-aligned with the name** — both start at the same Y.
  - `name` — **Poppins Bold 8pt**, black
  - `title` — **Poppins Regular 8pt**, black
  - `description` — **Poppins Regular 8pt**, black
- **Right panel** is flexible:
  - If `extended_team` array is supplied → renders as a second team list (same row construction; default label `EXTENDED TEAM`, override with `right_label`)
  - Otherwise → renders `right_subheading` (blue eyebrow style, 8pt) + `right_body` (Poppins Regular 8pt) copy block
- **Footer present**

Content rules: up to 5 members per panel; description max 12 words per person. `right_body` max ~60 words if used.

### 3.20 Freeform — **Mode C reformat fallback only**
**Used by the deck skill's Mode C (reformat an existing .pptx) when a source slide's content shape doesn't match any of templates 3.1–3.19. Not for new authoring.**

- Background: white
- **Eyebrow** at the standard top-left position (MANDATORY) — supplied by the skill, inferred from source content if the original deck had no eyebrow
- **Optional heading pair** — if rendered, uses the narrow heading area in two-column mode (left text column) or the wide heading area (full-width text-only mode). Headline pair is skipped when the source slide has no heading.
- **Interior layout** driven by an `elements: [...]` array. Three element kinds:
  - `{kind: "text",  text, heading?}` — heading rendered Poppins Bold 12pt; body Poppins Regular 10pt, line-spacing 1.3.
  - `{kind: "image", image_path}`     — full-bleed within its allotted cell.
  - `{kind: "table", headers, rows}`  — same styling as `3.10 Table` (dark header row `#1A1A1A`, alternating `#F7F7F7` body rows).
- **Layout selection** (chosen by `build_freeform()`):
  - **Both text and image elements present** → two-column split. Text/tables stack in the LEFT column at `x = 0.80, w = 10.94 cm`. A single image fills the RIGHT panel full-bleed `x = 12.70, w = 12.70 cm, top:0 → bottom`. Multiple images stack evenly in the right column within the content band (`y = 5.30 → 13.25`).
  - **Text-only** → full content width (`x = 0.80, w = 23.80 cm`), stacked.
  - **Image-only** → 1 image fills the full content band; 2 images split it horizontally (with a 0.30 cm gap); 3+ wrap into a 2-column grid.
- **Footer present** (MANDATORY)

Content rules: keep `elements` to ≤6 per slide. Each text block max ~80 words (legibility cap after auto-layout). The interior is intentionally permissive — the brand-locked frame (eyebrow + footer + type/colour) does the brand-fidelity work. Any new spec field that doesn't fit a more specific template lives here.

**Hard rule:** never reach for `freeform` when authoring (Mode A or B). If a Mode A/B slide doesn't fit any other template, the right answer is to reshape the content into one of 3.1–3.19, not to use freeform.

---

## 4. Per-slide formatting conventions

### Bullets
- `•` bullet character, **10pt** Poppins Regular
- Max 4 per slide; one idea per bullet, max 12 words
- No sub-bullets — use a card layout or a new slide

### Inline labels in blocks
Labels appear before body text in right-side blocks and cards:
```
TAKEAWAY: Body text in regular weight.
```
- Label: Poppins Bold 9pt, `#2B35F5` blue, ALL CAPS, followed by `: `
- Body: Poppins Regular 10pt, `#0D0D0D`

Common labels:
- `TAKEAWAY:` — what this means for the client
- `OPPORTUNITY:` — what action is recommended
- `THE THOUGHTFUL WAY:` — how TTA approaches this
- `CONTEXT:` — background or benchmark

### Bold text in body
- Bold only for: card headings, label prefixes, Poppins Bold sublines
- Do not bold random words in body — use a new heading instead

---

## 5. Deck structures

> **Variety mandate (May 2026):** every example deck below is illustrative,
> not prescriptive. When generating a real deck, match the template to the
> content and respect the **35 % cap** in §5a — never let a single layout
> dominate. The pitch-deck example below has been rewritten to use a wider
> mix and shows what a properly varied deck looks like.

### 5a. Template variety rule (MANDATORY)

A deck must use a **mix** of templates — never a majority of one layout.

1. **Hard cap:** no single slide type may exceed **35 %** of the slides in a deck. For a 10-slide deck, no template appears more than 3 times.
2. **Minimum spread:** beyond cover + closing, use at least **4 different** content slide types in any deck of 6+ slides.
3. **`content_split` is overused.** Reach for it only when the slide genuinely needs a left heading + body and 2–3 right-side evidence blocks. Otherwise pick the more specific template:
   - heading + one supporting image → `image_right_third` / `image_left_third`
   - heading + chart, screenshot, or hero visual → `content_right_half` / `content_left_half`
   - full-page chart or dashboard → `full_page_data`
   - 3–5 sequential steps → `timeline` (or `content_3col` / `content_4col` if no time axis)
   - principles or value props → `block_list`
   - team intros or credentials → `our_team`
   - 4-item framework or matrix → `content_2x2`
   - parallel workstreams or quarterly plans → `content_list`

When planning a deck: first decide what each slide is *communicating*, then pick the most specific template available. Audit the final slide list — if any template appears more than the 35 % cap, swap some instances for the next-best-fitting layout.

### Pitch deck (10 slides) — varied template mix

| # | Slide type | Content |
|---|---|---|
| 1 | `cover` | Agency + deck title + client + date |
| 2 | `callout_dark` | The problem / industry pain point |
| 3 | `callout_light` | Our positioning / why we exist |
| 4 | `our_team` | About the agency + core team |
| 5 | `content_3col` | Services / pillars |
| 6 | `content_right_half` | Case study headline + hero image of the work |
| 7 | `stats` | Key metric / proof point |
| 8 | `block_list` | Our differentiators (3 principles) |
| 9 | `timeline` | Our 4-step engagement process |
| 10 | `closing` | Next steps + tagline |

Template count: cover 1, callout_dark 1, callout_light 1, our_team 1, content_3col 1, content_right_half 1, stats 1, block_list 1, timeline 1, closing 1 — no template repeats. ✓

### Case study (5 slides)

| # | Slide type | Content |
|---|---|---|
| 1 | `cover` | Client name + project title + date |
| 2 | `image_right_third` | Client background + objectives + brand image |
| 3 | `content_split` | Strategy + approach (right blocks = key tactics) |
| 4 | `stats` | Primary result |
| 5 | `closing` | Summary + next steps |

### Monthly report (8–12 slides)

| # | Slide type | Content |
|---|---|---|
| 1 | `cover` | Client + month + year |
| 2 | `section` | Executive Summary |
| 3 | `full_page_data` | Overall performance dashboard (full-bleed) |
| 4 | `stats` | Key metric highlight |
| 5 | `section` | Channel Performance |
| 6 | `table` | Per-channel performance table |
| 7 | `content_right_half` | Top creative + screenshot |
| 8 | `block_list` | Three key learnings |
| 9 | `content_3col` | Next-month priorities |
| 10 | `closing` | Next steps |

### Strategy / proposal (12–15 slides)

| # | Slide type | Content |
|---|---|---|
| 1 | `cover` | Title + client + date |
| 2 | `callout_dark` | The problem we're solving |
| 3 | `content_right_half` | Audit findings + supporting chart |
| 4 | `stats` | Key gap or opportunity metric |
| 5 | `section` | Our Approach |
| 6 | `callout_light` | Strategic positioning statement |
| 7 | `content_3col` | Strategy pillars |
| 8 | `timeline` | Month-by-month activity plan |
| 9 | `section` | Investment |
| 10 | `table` | Budget / channel allocation |
| 11 | `our_team` | Why Thoughtful + team |
| 12 | `image_left_third` | Case study proof point + image |
| 13 | `content_2x2` | What's included / what's not |
| 14 | `closing` | Next steps + CTA |

---

## 6. PowerPoint shape defaults — strip the inherited drop shadow

PowerPoint applies a **preset shape style** to every autoshape added via the API, and that preset includes a soft drop shadow. Setting `fill.solid()` only overrides the fill; the shadow stays inherited from the style. The result is a faint shadow under every card, box, and quadrant — directly violating §9 *Drop shadows — never*.

**Fix in `generate_deck.py`:** the `_no_shadow(shape)` helper appends an empty `<a:effectLst/>` to the shape's `<p:spPr>`. An explicit empty effect list overrides any inherited style effect. The helper is applied automatically inside `_rect()` and on the table `GraphicFrame` in `build_table()`. Any new shape-creation code must call `_no_shadow()` on the created shape (or use `_rect()` which does it for you).

**Anywhere a shape is added directly via `slide.shapes.add_shape(...)`, `slide.shapes.add_table(...)`, or similar, _no_shadow must be called on the returned shape.**

## 7. Single-text-box rule for headlines

Per `design.md` §5 — every headline lives in **one text frame**, never two stacked. In python-pptx:

```python
tf = _box(slide, x, y, w, h)
_para(tf, first=True, line_spacing=1.0)    # line 1: Poppins Bold
_para(tf, line_spacing=1.0)                # line 2: Kaisei + Poppins-Bold blue dot
```

A wrapped line 1 pushes line 2 down naturally. Already implemented in `_heading_pair()`, `build_callout_dark`, `build_callout_light`, `build_cover`, `build_section`, and `build_stats` (stat + context now in a single frame as of 2026-05-08).

## 8. Google Slides notes

Decks upload to Google Slides via the Drive API (auto-converting from `.pptx`):

- **Fonts** Poppins and Kaisei Decol are both native in Google Slides — no substitution
- **Positioning** uses `Cm()` units which map accurately post-conversion
- **Slide dimensions** (25.4 × 14.29 cm) are preserved on upload
- **Table formatting** (fills, font sizes) converts correctly
- **Logo images** embed in the `.pptx` and transfer on upload
- After upload, presenter can edit text directly — brand structure is a starting point, not a locked template

---

## 7. Imagery in decks

The deck generator does **not** embed stock images. Images are inserted manually in Google Slides or PowerPoint after generation. See `design.md` §7 for full photography rules. Deck-specific notes:

- **Cover slides:** the generator sets a flat `#141414` background. Replace with a dark-overlaid photo in Slides if a cover image is desired.
- **Right panel of content_split:** portrait or square crops work best at ~12 × 11 cm.
- **Team/people photos:** circular crop, equal size, arranged in a row on a content_split slide.

---

*Source: TTA deck template, May 2025. Update this file when the master template or `generate_deck.py` changes.*
