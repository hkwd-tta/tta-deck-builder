---
name: deck
description: Use this skill whenever the user asks to build, draft, generate, outline, or template a TTA presentation deck — pitch deck, case study, monthly report, strategy proposal, internal update, sales deck, board update, or anything similar. Always plans the slide sequence with the user before generating. Produces a brand-locked .pptx the user uploads to Google Slides manually. Two modes: (A) template with placeholder copy, (B) populated with Claude-authored content plus gap markers and recommendations. Defer to `design.md` and the `tta-brand` skill for all brand rules.
---

# Deck — TTA presentation builder

You build branded `.pptx` decks for The Thoughtful Agency. Every deck the agency ships passes through this skill, so the bar for brand fidelity, content discipline, and user collaboration is high.

**Brand authority (in order):**
1. The `tta-brand` skill — auto-loads the full design system.
2. `design.md` at the project root — canonical source for colour, type, voice, logo, photography, motion, accessibility.
3. `deck-tool/deck-style-guide.md` — deck-specific implementation detail (cm dimensions, per-slide-type construction).

If any guidance in this file disagrees with the above, those win.

---

## 1. Operating rules — read first

1. **Never generate before the user approves a slide sequence.** No silent one-shot generation. The planning step (§3) is mandatory, regardless of mode.
2. **Output is `.pptx` only — no auto-upload.** The user uploads to Google Slides manually (Drive → right-click → *Open with Google Slides* → File → *Save as Google Slides*). Never run with the upload enabled.
3. **All deck building goes through [generate_deck.py](../../deck-tool/generate_deck.py).** Do not re-implement slide construction in Python or in chat. Construct a JSON spec and invoke the script via the bundled `tta-generate-deck` wrapper (see §6).
4. **The `client` field is empty for internal decks.** Never set it to "The Thoughtful Agency" or any agency-name variation — the footer adds the agency name automatically and will duplicate it.
5. **Banned vocabulary is non-negotiable.** Never write: *synergy · leverage · unlock · disrupt · revolutionary · game-changing · best-in-class · world-class · seamless · curated · journey · solutions · ROI-driven*. No exclamation marks anywhere in deck copy.
6. **Headline pair structure is non-negotiable.** Every content/callout/stats/table slide has BOTH `headline` (Poppins Bold, punchy, 3–6 words, NO closing dot) AND `subline` (Kaisei Decol, elegant elaboration, 3–7 words, NO closing dot — the script adds the blue full stop). Both sentence case.
7. **Eyebrow header is mandatory on every slide except `cover`, `section`, and `closing`.** Always supply both `eyebrow_bold` (blue Poppins Bold, ALL CAPS) and `eyebrow_regular` (black/white Poppins Regular, ALL CAPS) — never leave them out, never leave them empty. The skill must include them in **every** Mode A placeholder slide that supports them, and **every** Mode B authored slide that supports them. Cover, section, and closing are the only exceptions because their layouts have no eyebrow lane.
8. **Template variety is non-negotiable.** A deck must use a MIX of templates. **No single slide type may exceed 35 % of the slides in a deck** (for a 10-slide deck: max 3 instances of one type). In any deck of 6+ slides, beyond cover + closing, use **at least 4 different** content slide types. `content_split` has been historically overused — only reach for it when the slide genuinely needs left heading + body + 2–3 right-side blocks. For everything else, pick a more specific template (§4.13–4.20). Audit the slide list at §3.2 before asking for sign-off — if any one type appears more than the cap, swap some instances.
9. **If unsure about a rule, read `design.md` rather than guessing.**

---

## 2. Mode selection

Two distinct modes. Detect from the user's request; ask if ambiguous.

### Mode A — Template (placeholder copy)

User wants a blank, brand-locked skeleton to fill in themselves.

Triggers: *"blank template", "skeleton deck", "I'll fill it in", "give me the template", "set up the slides and I'll write the copy", "template for me to upload"*.

Output: a `.pptx` with full brand styling — correct fonts, sizes, colours, layout, footer, logo — but every copy field contains an explicit placeholder like `[HEADLINE]`, `[SUBLINE]`, `[BODY — max 35 words]`, `[TAKEAWAY: max 25 words]`. Placeholders inherit the correct typography so the user just over-types.

### Mode B — Populated (Claude authors content)

User wants Claude to draft the actual deck copy onto the right slide types.

Triggers: *"draft a deck", "write me a pitch", "build out the content", "create a deck for X based on Y", "fill in the deck", "populate"*.

Output: a `.pptx` with Claude-authored copy on every slide where source material allows. Where information is missing, the relevant fields use `[MISSING: short description of what's needed]`. Alongside the file path, return a written recommendations summary (extra slides to consider, weak headlines that need a stat, brand-compliance flags).

### Ambiguous

If the request could go either way (e.g. *"build me a deck for Acme"*), ask once: *"Do you want me to draft the content myself (Mode B), or set up the structure so you can fill it in (Mode A)?"* Then proceed.

---

## 3. The mandatory planning step

Before generation in **either** mode, work through these four steps with the user:

### 3.1 Q&A — gather the brief

Ask whichever of these are not already supplied. Keep it tight — one message, bulleted.

- **Purpose** — what is this deck *for*? (pitch, case study, monthly report, strategy proposal, internal share-out, board update, …)
- **Audience** — who reads it? (prospect, client decision-maker, internal team, exec, board)
- **Client / internal** — client name (leave blank for internal)
- **Length** — approximate slide count (or "let me suggest one")
- **Deadline / context** — anything that changes the framing
- **Deck label** — short ALL-CAPS footer label (2–4 words, e.g. `PITCH DECK`, `FY26 STRATEGY`, `Q3 REPORT`). Suggest one if not given.
- **Source material** — what does the user already have? (rough copy, stats, case study facts, screenshots, links)

### 3.2 Propose a slide sequence

Present a slide-by-slide table the user can react to:

```
#   Type            Working headline                Source / gap
---------------------------------------------------------------
1   cover           Acme — pitch                    Client name confirmed
2   callout_dark    The category is loud            Needs your POV
3   content_split   Who we are                      Use existing about copy
4   content_3col    Three services                  Confirm scope
5   stats           42% lift                        [MISSING: stat]
6   content_split   Case study — Maya               Use Maya deck source
7   content_2x2     Our process                     Already on slide library
8   closing         Next steps                      Briefing · Strategy · Build
```

Anchor on one of the four blueprints (§5) when it fits; propose a custom sequence when none does. Keep proposed length aligned to the user's purpose — pitches are usually 8–12 slides, monthly reports 8–12, case studies 4–6, strategy proposals 12–18.

### 3.3 Flag gaps & make recommendations

Call out anything that should change the sequence before generation:

- **Missing source** — *"You haven't given me a headline stat — slide 5 will read flat without one. Do you have a number, or shall we drop the stats slide?"*
- **Recommended additions** — *"For a pitch deck of this length, I'd add a `callout_light` between 3 and 4 to land the positioning. Want to include one?"*
- **Brand-compliance flags** — banned vocabulary in source material, exclamation marks, deck-label too long, headline ideas longer than 6 words.

### 3.4 Confirm before generating

Get explicit user sign-off on the sequence. Accept edits and iterate. **Only generate after the user says go.**

---

## 4. Slide template catalogue

The script supports **20 slide types**. Each entry below covers visual character, best/avoid uses, the required JSON fields, content limits, and the Mode A placeholder pattern. (For exact cm dimensions and grid maths, see [deck-style-guide.md](../../deck-tool/deck-style-guide.md).)

> **Universal rules** — Headline pair structure (`headline` then `subline`) is mandatory on `callout_dark`, `callout_light`, `content_*`, `image_*`, `stats`, `table`, `timeline`, `block_list`, `our_team`, and `full_page_data`. **Eyebrow header is mandatory on every slide except `cover`, `section`, and `closing`** (§1.7). Always supply `eyebrow_bold` (blue Poppins Bold, ALL CAPS, 1–3 words — a category word like `BRAND` / `STRATEGY` / `RESULTS`) AND `eyebrow_regular` (Poppins Regular, ALL CAPS, 2–5 words — a descriptor phrase). Together they read as a single line, e.g. `STRATEGY — how we plan`. Mode A placeholder pattern: `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`.
>
> **Choosing a template — quick decision tree:**
> - Heading + one supporting image → `image_right_third` / `image_left_third`
> - Heading + chart, screenshot, or hero visual at equal weight → `content_right_half` / `content_left_half`
> - Full-page chart, dashboard, or large data viz → `full_page_data`
> - 3–5 sequential or phased steps with a time axis → `timeline`
> - 3 / 4 parallel pillars or services (no time axis) → `content_3col` / `content_4col`
> - 4 quadrants or non-sequential comparisons → `content_2x2`
> - Parallel workstreams or weekly/monthly lists → `content_list`
> - Principles, value props, manifesto items → `block_list`
> - Team intros, credentials, capabilities → `our_team`
> - Single bold insight or data point → `callout_dark` / `stats`
> - Brand positioning or philosophy moment → `callout_light`
> - Genuine left-heading + 2–3 evidence blocks → `content_split` (use sparingly)
> - Tabular data → `table`

### 4.1 `cover`

- **Visual** — Dark `#141414`, white text, logo top-left, title bottom-left at 60pt Poppins Bold ALL CAPS, no footer.
- **Best for** — Slide 1. Single deck title. Optionally client/subtitle.
- **Avoid for** — Any non-opening surface. Long titles (>6 words).
- **Required fields** — `type: "cover"`, `title`, `subtitle` (client name; empty for internal).
- **Limits** — `title` ≤6 words; `subtitle` is short (client name).
- **Mode A placeholder** — `title: "[DECK TITLE — MAX 6 WORDS]"`, `subtitle: "[CLIENT NAME OR LEAVE BLANK]"`.

### 4.2 `section`

- **Visual** — Light `#F5F5F3`, black text, logo top-left, title bottom-left at 48pt Poppins Bold ALL CAPS, no footer.
- **Best for** — Opening a major section in longer decks (strategy, monthly report). Acts as a chapter break.
- **Avoid for** — Short decks (<8 slides) where section dividers add no rhythm.
- **Required fields** — `type: "section"`, `title`, optional `body` one-line descriptor.
- **Limits** — `title` ≤4 words ALL CAPS.
- **Mode A placeholder** — `title: "[SECTION TITLE]"`, `body: "[OPTIONAL ONE-LINE DESCRIPTOR]"`.

### 4.3 `callout_dark`

- **Visual** — Dark `#141414`, white text, 36pt headline pair centred-left, footer present.
- **Best for** — Landing a single insight, a strong POV, a problem statement.
- **Avoid for** — Dense content. Long copy. Multi-point ideas (split into multiple callouts or a `content_split`).
- **Required fields** — `type: "callout_dark"`, `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`. Optional `body` ≤35 words.
- **Limits** — Headline 3–6 words, subline 3–7 words, body ≤35 words.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline: "[POPPINS BOLD LINE 1 — 3–6 WORDS]"`, `subline: "[KAISEI LINE 2 — 3–7 WORDS]"`, `body: "[OPTIONAL — MAX 35 WORDS]"`.

### 4.4 `callout_light`

- **Visual** — Light `#F5F5F3`, black text, 36pt headline pair, **no footer** (flow-breaking moment).
- **Best for** — Brand positioning, philosophy, agency POV, mid-deck pause.
- **Avoid for** — Sales claims or numbers (use `stats` or `callout_dark`).
- **Required fields** — Same as `callout_dark` but `type: "callout_light"`.
- **Limits** — Same as `callout_dark`.
- **Mode A placeholder** — Same shape as `callout_dark`.

### 4.5 `content_split`

- **Visual** — Light bg, left panel = headline pair + supporting body (≤35 words), right panel = 2–3 evidence blocks each with heading + `TAKEAWAY:` / `OPPORTUNITY:` / `THE THOUGHTFUL WAY:` label + body. Footer present.
- **Best for** — Default content slide. About-us, services intro, case-study walkthrough, differentiators.
- **Avoid for** — Pure number moments (use `stats`), 4+ parallel points (use `content_2x2` or `content_4col`).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `body`, `right_blocks` (array of `{heading, label, body}`).
- **Limits** — Max 3 right-blocks. Each block: heading 4–7 words, body ≤25 words.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, plus `right_blocks` array with 3 entries: `{ heading: "[BLOCK HEADING]", label: "TAKEAWAY", body: "[MAX 25 WORDS]" }`.

### 4.6 `content_3col`

- **Visual** — Light bg, full-width headline pair top, 3 numbered cards `#EBEBEB` below. Footer present.
- **Best for** — 3 pillars, 3 services, 3 steps, 3 phases.
- **Avoid for** — 4+ points (use `content_4col` or `content_2x2`).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, `columns` (array of `{heading, body, optional bullets}`).
- **Limits** — Exactly 3 columns. Column body ≤25 words, max 3 bullets ≤10 words each.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, plus 3 columns: `{ heading: "[COLUMN HEADING]", body: "[MAX 25 WORDS]" }`.

### 4.7 `content_4col`

- **Visual** — Same as `content_3col` but 4 cards.
- **Best for** — 4-part frameworks, 4 phases, 4 service tiers.
- **Avoid for** — Cards that would crowd at 4-up (use `content_split` or two `content_2x2`s).
- **Required fields / Limits** — Same shape as `content_3col`, exactly 4 columns. Keep card body tighter (≤20 words) at this density.
- **Mode A placeholder** — 4 columns, same pattern.

### 4.8 `content_2x2`

- **Visual** — Light bg, full-width headline pair top, 4 boxes in a 2×2 grid below. Footer present.
- **Best for** — 4-item comparisons, 4-quadrant frameworks (e.g. effort/impact), 4 process steps where order matters less than the four-ness.
- **Avoid for** — Sequenced steps (use `content_4col` so the order reads left to right).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, `boxes` (array of 4 `{heading, body}`).
- **Limits** — Exactly 4 boxes. Box body ≤20 words.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, plus 4 boxes: `{ heading: "[BOX HEADING]", body: "[MAX 20 WORDS]" }`.

### 4.9 `content_list`

- **Visual** — Light bg, full-width headline pair top, 4 columns of headed bullet lists below. Footer present.
- **Best for** — Weekly/monthly plans, quarterly milestones, multi-track timelines, agendas.
- **Avoid for** — Conceptual frameworks (use `content_2x2` or `content_4col`).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, `columns` (array of `{heading, optional subheading, bullets}`).
- **Limits** — Max 4 columns, max 4 bullets per column, ≤10 words per bullet.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, plus 4 columns: `{ heading: "[WEEK/MONTH]", bullets: ["[ITEM 1]", "[ITEM 2]", "[ITEM 3]"] }`.

### 4.10 `stats`

- **Visual** — Dark `#141414`, white text, single oversized metric centred (44pt Poppins stat + 44pt Kaisei context). Footer present.
- **Best for** — Landing a single headline number (CTR lift, revenue, audience growth, NPS).
- **Avoid for** — Multi-stat comparisons (use a `table` or two adjacent `stats` slides).
- **Required fields** — `type: "stats"`, `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, `stat`, `context`.
- **Limits** — `stat` is short (`42%`, `2.4×`, `$1.2M`), `context` ≤7 words.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, `stat: "[NUMBER]"`, `context: "[CONTEXT — MAX 7 WORDS]"`.

### 4.11 `table`

- **Visual** — Light bg, left panel = headline pair + body, right panel = data table with dark header row `#1A1A1A` and alternating row `#F7F7F7`. Footer present.
- **Best for** — Campaign plans, budgets, deliverables matrices, pricing tiers.
- **Avoid for** — Anything where the prose tells the story better than the grid (use `content_split`).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `body`, `table: {headers: [...], rows: [[...], ...]}`.
- **Limits** — Keep to ≤4 columns and ≤6 rows for legibility.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, plus `headers: ["[COL 1]", "[COL 2]", "[COL 3]"]`, `rows: [["[VAL]", "[VAL]", "[VAL]"], ...]`.

### 4.12 `closing`

- **Visual** — Dark `#141414`, centred layout, intro line (32pt Kaisei) + action items (32pt Poppins Bold) + tagline (10pt ALL CAPS, last word bold). No footer.
- **Best for** — Final slide. Action items + sign-off.
- **Avoid for** — Anywhere but the final slide.
- **Required fields** — `type: "closing"`, `intro` (e.g. "Next Steps"), `items` (2–4 short labels), `tagline` (defaults to `LET'S MAKE IT THOUGHTFUL`).
- **Limits** — `items` 1–4 words each — labels, not sentences (e.g. `Briefing`, `Strategy`, `Partnership`).
- **Mode A placeholder** — `intro: "[INTRO LINE]"`, `items: ["[ACTION 1]", "[ACTION 2]", "[ACTION 3]"]`, `tagline: "LET'S MAKE IT THOUGHTFUL"`.

### 4.13 `image_right_third`

- **Visual** — White bg, text on left two-thirds, full-bleed image on the right ⅓ (8.91 × 14.29 cm, edge to edge). Footer present.
- **Best for** — Feature spotlight, hero story with one strong supporting image. Replaces `content_split` when the right column would just be one supporting image rather than evidence blocks.
- **Avoid for** — Multi-point content (use `content_split` or a card layout).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `body`, optional `image_path` (placeholder rendered if absent).
- **Limits** — `body` ≤35 words.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, `body` placeholders; omit `image_path` so the placeholder rectangle renders.

### 4.14 `image_left_third`

- **Visual** — Mirror of `image_right_third`. Image on the left ⅓, text on the right two-thirds.
- **Best / Avoid / Fields / Limits / Mode A** — Same as 4.13.

### 4.15 `content_right_half`

- **Visual** — White bg, text on the left half (~11 cm wide), full-bleed content panel on the right half (12.72 × 14.29 cm). Footer present.
- **Best for** — Hero visual paired with copy — screenshots, dashboards, big product imagery where the visual deserves equal weight to the words.
- **Avoid for** — Decorative images with little narrative weight (use `image_right_third` instead).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `body`, optional `image_path`.
- **Limits** — `body` ≤35 words.
- **Mode A placeholder** — Same shape as 4.13 — include `eyebrow_bold` + `eyebrow_regular`. Omit `image_path`.

### 4.16 `content_left_half`

- **Visual** — Mirror of `content_right_half`. Panel on the left half, text on the right.
- **Best / Avoid / Fields / Limits / Mode A** — Same as 4.15.

### 4.17 `full_page_data`

- **Visual** — White bg, eyebrow + **single-line headline** (Poppins Bold 28pt — no Kaisei subline, no blue full stop), then **one full-width panel** below (23.8 × 10.21 cm) for a chart, dashboard, diagram, or full-page table. Footer present.
- **Best for** — Full-page chart, complex flow diagram, KPI dashboard screenshot, large data table.
- **Avoid for** — Anything that already fits in a smaller card. Don't use as a placeholder for "I'll add an image later" — use `image_right_third` or `content_right_half` for that.
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline` only (no `subline` — this is the only content slide type that uses a single-line headline), then EITHER `image_path` OR `table: {headers, rows}` (or neither — placeholder will render).
- **Limits** — `headline` 3–6 words. If `table`: keep ≤6 columns, ≤10 rows for legibility at full bleed.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline: "[HEADLINE — 3–6 WORDS]"`; omit both `image_path` and `table` so the placeholder rectangle renders. Any `subline` field passed in is silently ignored.

### 4.18 `timeline`

- **Visual** — White bg, wide heading pair top, optional one-line `subheading` in **Poppins Regular 10pt** beneath the heading pair, horizontal blue line at y ≈ 5.28 with **blue circle markers** (`0.34 cm` diameter) above 3–5 numbered cards (`01`–`05`) sitting on a grey card row. Footer present.
- **Best for** — Process steps, phased rollouts, quarterly roadmaps — anywhere the order matters as a time/phase sequence.
- **Avoid for** — Non-sequential lists (use `content_3col` / `content_4col`) or 6+ items (split across two slides).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `subheading` (Poppins Regular 10pt one-liner), `items` (array of `{subheading, body?, bullets?}`).
- **Limits** — 3–5 items. Slide-level `subheading` ≤10 words. Item `subheading` 2–5 words (rendered in Kaisei inside each card). Body ≤20 words OR up to 3 bullets ≤10 words each.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, `subheading: "[ONE-LINE DESCRIPTOR]"` plus 4 items: `{ subheading: "[STEP HEADING]", body: "[MAX 20 WORDS]" }`.

### 4.19 `block_list`

- **Visual** — White bg, wide heading pair top, optional one-line `subheading` in **Poppins Regular 10pt** beneath the heading pair, 2–4 grey blocks stacked on the **left half only** (12.69 cm wide, 1.97 cm tall each). Right half left intentionally empty — do not fill it. Footer present.
- **Best for** — Principles, brand pillars, value props, manifesto items — short labelled statements where breathing room is part of the visual identity.
- **Avoid for** — Content that needs more than ~18 words per item (use `content_split` or `content_3col` with bullets).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `subheading` (Poppins Regular 10pt one-liner), `blocks` (array of `{subheading, body}`).
- **Limits** — 2–4 blocks. Slide-level `subheading` ≤10 words. Each block `subheading` 2–4 words. Body max 18 words — one statement per block.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, `subheading: "[ONE-LINE DESCRIPTOR]"` plus 3 blocks: `{ subheading: "[PRINCIPLE LABEL]", body: "[ONE LINE STATEMENT — MAX 18 WORDS]" }`.

### 4.20 `our_team`

- **Visual** — White bg, wide heading pair top, optional one-line `subheading` in **Poppins Regular 10pt** beneath the heading pair, two grey panels side by side (11.65 × 8.42 cm each).
  - **Panel padding:** `0.69 cm` on top, left, and right (uniform). Bottom padding is content-dependent — rows pack from the top with a fixed `1.25 cm` row height, so the bottom of the last row sits wherever it lands.
  - **Left panel:** blue panel label (`CORE TEAM` by default, 8pt Poppins Bold all-caps in blue) + up to 5 member rows. Each row contains an auto-generated initials avatar (blue circle, `0.83 × 0.82 cm`, **7pt Poppins Bold** white initials, **top-aligned with the name**) and the member text alongside:
    - `name` — **Poppins Bold 8pt**, black
    - `title` — **Poppins Regular 8pt**, black
    - `description` — **Poppins Regular 8pt**, black
  - **Right panel:** either a second team list (same row construction; default label `EXTENDED TEAM`) OR a `right_subheading` (blue 8pt eyebrow) + `right_body` (Poppins Regular 8pt) copy block.
  - Footer present.
- **Best for** — Team intros, capability summaries, credentials, "who you'll work with" slides.
- **Avoid for** — Single-person bios (use `image_right_third` with a photo instead).
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline`, `subline`, optional `subheading` (Poppins Regular 10pt one-liner), `team` (array of `{name, title, description}`), plus EITHER `extended_team` (same shape) OR `right_subheading` + `right_body`.
- **Optional overrides** — `left_label` (default `CORE TEAM`), `right_label` (default `EXTENDED TEAM`).
- **Limits** — Up to 5 members per panel. `description` max 12 words per person. `right_body` max ~60 words.
- **Mode A placeholder** — `eyebrow_bold: "[EYEBROW BOLD]"`, `eyebrow_regular: "[EYEBROW REGULAR]"`, `headline`, `subline`, `subheading: "[ONE-LINE DESCRIPTOR]"`, `team`: 3 entries `{ name: "[FIRST LAST]", title: "[ROLE]", description: "[ONE LINE BIO — MAX 12 WORDS]" }`; `right_subheading: "[RIGHT PANEL LABEL]"`, `right_body: "[SUPPORTING COPY — MAX 60 WORDS]"`.

---

## 5. Deck blueprints

Four starting points pulled from `deck-style-guide.md`. Each respects the **35 % variety cap** in §1.8 and shows a *varied* template mix — these are illustrative, not prescriptive. Customise freely, but never let one template dominate.

### Pitch deck (10 slides) — when winning a new client

1. `cover` — deck title + client
2. `callout_dark` — the problem / category POV
3. `callout_light` — the agency positioning
4. `our_team` — who we are (left = core team, right = capability summary)
5. `content_3col` — services / pillars
6. `content_right_half` — case study + hero image of the work
7. `stats` — headline outcome
8. `block_list` — our differentiators (3 principles)
9. `timeline` — our 4-step engagement process
10. `closing` — next steps

*Template count: every type used at most once. ✓*

### Case study (5 slides) — when proving a result

1. `cover`
2. `image_right_third` — background & objective + brand image
3. `content_split` — strategy & approach (right blocks = key tactics)
4. `stats` — headline metric
5. `closing`

*Template count: each type once. ✓*

### Monthly report (10 slides) — when reporting performance

1. `cover`
2. `section` — *Performance*
3. `full_page_data` — overall dashboard (full-bleed chart or screenshot)
4. `stats` — headline number
5. `section` — *Channels*
6. `table` — channel performance
7. `content_right_half` — top creative + screenshot
8. `block_list` — three key learnings
9. `content_3col` — next month's focus
10. `closing`

*Template count: `section` × 2 (20%), all others × 1. ✓*

### Strategy / proposal (14 slides) — when shaping FY plans

1. `cover`
2. `callout_dark` — the strategic challenge
3. `content_right_half` — audit findings + supporting chart
4. `stats` — landing the opportunity
5. `section` — *Approach*
6. `callout_light` — guiding principle
7. `content_3col` — pillars
8. `timeline` — quarterly roadmap
9. `section` — *Investment*
10. `table` — budget / scope
11. `our_team` — measurement team + ways of working
12. `image_left_third` — case study proof point + image
13. `content_2x2` — milestones / risks matrix
14. `closing`

*Template count: `section` × 2 (14%), all others × 1. ✓*

### Variety self-check before generating

Before invoking the generator, count instances of each `type` in your slide spec:

```
for each unique type t:  count(t) / total_slides  ≤  0.35
```

If any type breaches the cap, swap some instances using the decision tree at the top of §4. Common swaps that resolve overuse of `content_split`:
- "left heading + supporting image" → `image_right_third`
- "left heading + chart/screenshot" → `content_right_half`
- "left heading + sequential steps" → `timeline`
- "left heading + 3 principles" → `block_list`
- "left heading + team list" → `our_team`

---

## 6. Invocation procedure

Once the user approves the slide sequence (§3.4), generate the deck:

1. **Construct the deck spec JSON in-memory.** Match the schema in [generate_deck.py](../../deck-tool/generate_deck.py) `PARSE_SYSTEM` (around lines 742–869). Top-level fields: `deck_type`, `title`, `client`, `date`, `deck_label`, `slides[]`. Do **not** re-invoke the brief parser — write the JSON directly. (Skipping the parser is faster, deterministic, and exactly what the user has just approved.)

2. **Apply per-mode content rules:**
   - **Mode A** — Every copy field gets a placeholder string in square brackets. Use the exact patterns from §4.
   - **Mode B** — Author copy following all §1 brand rules and the per-slide-type limits. For missing source, use `[MISSING: short description]` as the field value so the user can spot gaps in the rendered slide.

3. **Save the spec** to `~/Desktop/deck_spec_last.json` using the Write tool. This makes re-iteration trivial (§8).

4. **Pre-flight: ensure Python dependencies are installed.** Before invoking the generator for the first time in any session, run:

   ```bash
   tta-generate-deck --check-deps
   ```

   If the bundled wrapper reports missing dependencies it will `pip install` them silently and report success. If `pip` is missing entirely, surface a clear message to the user: *"You need Python 3 installed. Run `brew install python3` (Mac) or download from python.org, then try again."*

5. **Run the generator** using the bundled wrapper. It resolves to the plugin's `generate_deck.py` regardless of which directory the user is currently in:

   ```bash
   tta-generate-deck --json ~/Desktop/deck_spec_last.json --no-upload
   ```

   `--no-upload` is mandatory. Never omit it. Never call `python3 deck-tool/generate_deck.py` directly — the wrapper handles plugin-relative path resolution.

6. **Report to the user:**
   - PPTX path (printed by the script).
   - Mode A: instruct on Google Slides upload — *Drive → drag in the `.pptx` → right-click → Open with → Google Slides → File → Save as Google Slides*.
   - Mode B: same upload instructions **plus** a written summary of:
     - Slides where source was missing (and what's needed to fill them).
     - Sequence changes you recommend on a second pass.
     - Any brand-compliance issues you couldn't resolve (e.g. user-supplied vocabulary that breaches §1.5 or missing eyebrow fields that breach §1.7).

---

## 7. Brand guardrails — quick reference

Distilled from `design.md` for use during generation. For anything not listed here, defer to the `tta-brand` skill or `design.md`.

### Voice
- Sentence case everywhere except: cover/section titles, eyebrow labels, footer, tagline (all ALL CAPS).
- No exclamation marks. No hype words. No emoji.
- Numerals for any quantity above nine; always for %, currency, time, dates.
- Em dash with spaces — like this — for asides.
- Banned: *synergy · leverage · unlock · disrupt · revolutionary · game-changing · best-in-class · world-class · seamless · curated · journey · solutions · ROI-driven*.

### Headline pair (mandatory on content/callout/stats/table)
```
headline:  Poppins Bold line 1 — 3–6 words, sentence case, NO closing dot
subline:   Kaisei Decol line 2 — 3–7 words, sentence case, NO closing dot
```
The script appends the blue full stop (`.` in `#2B35F5`, Poppins Bold weight) to `subline` automatically. Never include it yourself. Never reverse the order.

### Footer
Present on: `content_split`, `content_3col`, `content_4col`, `content_2x2`, `content_list`, `callout_dark`, `stats`, `table`.
Absent on: `cover`, `section`, `callout_light`, `closing`.
The script handles this automatically based on slide type — you just supply `client`, `date`, `deck_label`.

### Content density (per slide)
- `body`: ≤35 words
- `right_blocks` body: ≤25 words, ≤3 blocks
- `columns` body: ≤25 words, ≤3 bullets, ≤4 columns (≤3 for `content_3col`)
- `boxes` body: ≤20 words, exactly 4 boxes (2×2 only)
- `bullets`: ≤4 items, ≤10 words each
- `closing.items`: ≤4 items, 1–4 words each (labels, not sentences)
- `deck_label`: 2–4 words ALL CAPS

### Visual
- No drop shadows — anywhere. The script strips PowerPoint's inherited shadow on every shape. If you ever extend the script, call `_no_shadow()` on new shapes.
- No gradients, no rounded corners over 4px, no decorative icons, no off-palette colours.
- Logo top-left only on `cover` and `section`. Never elsewhere.

---

## 8. Re-iteration after a deck exists

Decks rarely land right on the first pass. The saved spec at `~/Desktop/deck_spec_last.json` is the canonical artefact for edits.

Common requests and how to handle them:

- **"Change slide N's headline."** — Read `~/Desktop/deck_spec_last.json`, edit the `headline` / `subline` for that slide, save, re-run with `--json`.
- **"Swap slide 4 from `content_3col` to `content_split`."** — Change `type`, restructure the fields (`columns` → `right_blocks`), save, re-run.
- **"Add a stats slide between 4 and 5."** — Insert a new object into `slides[]` at the right index, save, re-run.
- **"Make this Mode A version into Mode B."** — Walk back to §3, ask for source material, replace placeholders with authored copy, re-run.

When the user re-uploads to Google Slides after an edit, they overwrite the previous file in Drive (same filename pattern: `{CLIENT}_{TITLE}_{YEAR}.pptx`).

---

## 9. Failure modes & fixes

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: python_pptx` | Run `tta-generate-deck --check-deps` to auto-install. If that fails, the user is missing Python 3 — direct them to install it. |
| `ANTHROPIC_API_KEY` error | Only triggers if you call the brief parser. We don't — we write JSON directly. If it happens, you're invoking the script without `--json`. Re-check the command. |
| PPTX opens but fonts look wrong | Poppins and Kaisei Decol aren't installed on the viewing machine. Both are free on Google Fonts. Once uploaded to Google Slides, Slides serves them. |
| Footer missing on a slide that should have one | Likely an incorrect `type` value — verify against §4. |
| Slide has an unwanted Google Slides drop shadow after upload | Slides occasionally re-applies its default. Select the shape → Format options → Drop shadow → uncheck. Flag it to the user; if it's systemic, it's worth a fix in `generate_deck.py`'s `_no_shadow()` path. |
| Headline pair displays on one line stacked oddly | Headline or subline exceeds the word limit. Trim and re-run. |
