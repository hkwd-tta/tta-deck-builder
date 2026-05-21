---
name: deck
description: Use this skill whenever the user asks to build, draft, generate, outline, template, OR reformat/rebrand a TTA presentation deck — pitch deck, case study, monthly report, strategy proposal, internal update, sales deck, board update, or anything similar. Always plans the slide sequence with the user before generating. Produces a brand-locked .pptx the user uploads to Google Slides manually. Three modes: (A) template with placeholder copy, (B) populated with Claude-authored content plus gap markers and recommendations, (C) reformat — takes an existing .pptx and re-lays it out in TTA brand, preserving every slide's copy and images. Defer to `design.md` and the `tta-brand` skill for all brand rules.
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
3. **All deck building goes through [generate_deck.py](../../../deck-tool/generate_deck.py).** Do not re-implement slide construction in Python or in chat. Construct a JSON spec and invoke the script.
4. **The `client` field is empty for internal decks.** Never set it to "The Thoughtful Agency" or any agency-name variation — the footer adds the agency name automatically and will duplicate it.
5. **Banned vocabulary is non-negotiable.** Never write: *synergy · leverage · unlock · disrupt · revolutionary · game-changing · best-in-class · world-class · seamless · curated · journey · solutions · ROI-driven*. No exclamation marks anywhere in deck copy.
6. **Headline pair structure is non-negotiable.** Every content/callout/stats/table slide has BOTH `headline` (Poppins Bold, punchy, 3–6 words, NO closing dot) AND `subline` (Kaisei Decol, elegant elaboration, 3–7 words, NO closing dot — the script adds the blue full stop). Both sentence case.
7. **Eyebrow header is mandatory on every slide except `cover`, `section`, and `closing`.** Always supply both `eyebrow_bold` (blue Poppins Bold, ALL CAPS) and `eyebrow_regular` (black/white Poppins Regular, ALL CAPS) — never leave them out, never leave them empty. The skill must include them in **every** Mode A placeholder slide that supports them, and **every** Mode B authored slide that supports them. Cover, section, and closing are the only exceptions because their layouts have no eyebrow lane.
8. **Template variety is non-negotiable.** A deck must use a MIX of templates. **No single slide type may exceed 35 % of the slides in a deck** (for a 10-slide deck: max 3 instances of one type). In any deck of 6+ slides, beyond cover + closing, use **at least 4 different** content slide types. `content_split` has been historically overused — only reach for it when the slide genuinely needs left heading + body + 2–3 right-side blocks. For everything else, pick a more specific template (§4.13–4.20). Audit the slide list at §3.2 before asking for sign-off — if any one type appears more than the cap, swap some instances.
9. **If unsure about a rule, read `design.md` rather than guessing.**

---

## 2. Mode selection

Three distinct modes. Detect from the user's request; ask if ambiguous.

### Mode A — Template (placeholder copy)

User wants a blank, brand-locked skeleton to fill in themselves.

Triggers: *"blank template", "skeleton deck", "I'll fill it in", "give me the template", "set up the slides and I'll write the copy", "template for me to upload"*.

Output: a `.pptx` with full brand styling — correct fonts, sizes, colours, layout, footer, logo — but every copy field contains an explicit placeholder like `[HEADLINE]`, `[SUBLINE]`, `[BODY — max 35 words]`, `[TAKEAWAY: max 25 words]`. Placeholders inherit the correct typography so the user just over-types.

### Mode B — Populated (Claude authors content)

User wants Claude to draft the actual deck copy onto the right slide types.

Triggers: *"draft a deck", "write me a pitch", "build out the content", "create a deck for X based on Y", "fill in the deck", "populate"*.

Output: a `.pptx` with Claude-authored copy on every slide where source material allows. Where information is missing, the relevant fields use `[MISSING: short description of what's needed]`. Alongside the file path, return a written recommendations summary (extra slides to consider, weak headlines that need a stat, brand-compliance flags).

### Mode C — Reformat (rebrand an existing .pptx)

User has an existing `.pptx` (theirs or a client's, in any visual style) and wants it re-laid out in TTA brand. Copy stays the same, image content stays the same, pagination stays the same — only the layout, typography, colour, and frame change.

Triggers: *"reformat this deck", "rebrand this pptx", "rebuild the existing deck", "redo this deck in TTA brand", "convert this pptx to TTA", "make this deck look like ours", "apply our brand to this deck"* — any time the user supplies a path or upload of an existing `.pptx` and asks for it re-laid out.

Output: a `.pptx` matching the source slide-for-slide. Every slide's heading/subheading/body copy is preserved verbatim (subject to per-template caps — see §10.5). Embedded images are carried across. Eyebrow and footer are present on every slide where the chosen template supports them. Where no built-in template fits the source slide's content shape, the `freeform` fallback (§4.21) is used. Mode C **never rewrites copy** — it only re-houses it.

### Ambiguous

If the request could go more than one way (e.g. *"build me a deck for Acme"* could be A or B; *"rebuild this deck"* could be B or C — depending on whether a source file is supplied), ask once with the live options. Then proceed.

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

The script supports **21 slide types** — 20 brand-locked templates plus one Mode-C fallback (`freeform`, §4.21). Each entry below covers visual character, best/avoid uses, the required JSON fields, content limits, and the Mode A placeholder pattern. (For exact cm dimensions and grid maths, see [deck-style-guide.md](../../../deck-tool/deck-style-guide.md).)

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
- **Optional `image_path`** — absolute path to a hero photo. When supplied, the image is placed full-bleed and the script auto-overlays a dark scrim (`#141414` at ~62 % opacity) so the white title stays legible. Used in Mode C to carry across cover imagery from a source deck. Mode A/B almost never need it — leave it out unless the user supplies a specific image.
- **Limits** — `title` ≤6 words; `subtitle` is short (client name).
- **Mode A placeholder** — `title: "[DECK TITLE — MAX 6 WORDS]"`, `subtitle: "[CLIENT NAME OR LEAVE BLANK]"`.

### 4.2 `section`

- **Visual** — Light `#F5F5F3`, black text, logo top-left, title bottom-left at 48pt Poppins Bold ALL CAPS, no footer.
- **Best for** — Opening a major section in longer decks (strategy, monthly report). Acts as a chapter break.
- **Avoid for** — Short decks (<8 slides) where section dividers add no rhythm.
- **Required fields** — `type: "section"`, `title`, optional `body` one-line descriptor.
- **Optional `image_path`** — absolute path to a section background. When supplied, the image is placed full-bleed and the script auto-overlays a light scrim (`#F5F5F3` at ~74 % opacity) so the black title stays legible. Used in Mode C to carry across section imagery from a source deck.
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
- **Best for** — Full-page chart, complex flow diagram, KPI dashboard screenshot, large data table. **Also the right choice whenever the source slide is heading + one table with no body copy** — the table goes full-width here, where the standard `table` template would crop it to the right half.
- **Avoid for** — Anything that already fits in a smaller card. Don't use as a placeholder for "I'll add an image later" — use `image_right_third` or `content_right_half` for that.
- **Required fields** — `eyebrow_bold`, `eyebrow_regular`, `headline` only (no `subline` — this is the only content slide type that uses a single-line headline), then EITHER `image_path` OR `table: {headers, rows}` (or neither — placeholder will render).
- **Optional table-tuning fields** — when `table` is supplied, three optional fields tailor how it renders:
  - `col_widths: [w1, w2, ...]` — relative weights per column. Use whenever the source data has uneven content (e.g. a long "Event" cell next to single-character "x" cells). Weights are scaled to the full panel width, so `[5, 1.5, 1, 1, 1, 1]` gives column 1 five times the share of columns 3–6. Length must match `headers`.
  - `header_rows: [i, j, ...]` — zero-indexed row positions (within `rows`, not including the top header) that should render with the dark header style (white text, all caps, `#1A1A1A` fill). Use for calendar tables that repeat a date-divider row every few rows.
  - `highlight_filled: true` — non-empty cells get a brand-blue (`#2B35F5`) fill with white text; empty cells keep the default alternating grey/white. Use for activity-grid tables where filled cells represent scheduled activity (organic content calendars, channel-by-week heatmaps).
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

### 4.21 `freeform` — **Mode C fallback only**

- **Visual** — White bg, mandatory eyebrow top, optional Poppins Bold + Kaisei headline pair, footer present. Interior is driven by **either** an `elements` array (auto layout) **or** a `columns` array (explicit multi-column layout).
  - **Auto layout (`elements`)** — text/table blocks stack in the left column (≈10.94 cm), image blocks fill the right column (12.7 cm wide, full-bleed) when both are present. Text-only slides use the full 23.8 cm content width; image-only slides grid the images.
  - **Multi-column layout (`columns`)** — explicit column groups, each with its own `elements` stack and a relative `width` weight. Use this whenever the source slide is genuinely a multi-column composition (two tables side-by-side, body left + tables stacked right, etc.) — auto layout will stack everything vertically and look wrong.
- **Best for** — **Reformatting only.** Source slides whose content shape doesn't match any of templates 4.1–4.20 — odd compositions like "two short text blocks + two side-by-side images", a heading plus a diagram screenshot plus a quote, etc.
- **Avoid for** — **Never use freeform when authoring a new deck (Mode A or B).** If you find yourself reaching for it during Mode A/B, the right answer is to pick a more specific template and reshape the content into it. Freeform exists to preserve source content that genuinely doesn't fit any template — nothing more.
- **Required fields** — `type: "freeform"`, `eyebrow_bold`, `eyebrow_regular`, plus EITHER `elements` array OR `columns` array. Optional `headline` + `subline` (use whenever the source slide had a clear heading).
- **Element shapes** (used inside `elements` or inside each column's `elements`):
  - `{ "kind": "text",  "text": "…", "heading": "(optional sub-heading)" }`
  - `{ "kind": "image", "image_path": "/abs/path/to/extracted.png" }`
  - `{ "kind": "table", "headers": [...], "rows": [[...]] }`
- **Column shape** — `{ "width": <number>, "elements": [ … ] }`. `width` is a relative weight (e.g. `[1, 2]` makes column 2 twice as wide as column 1); the script scales weights to the full 23.8 cm content area. 2–3 columns is the sweet spot.
- **Common `columns` recipes** (drawn from real reformats):
  - **Two tables side-by-side** — `columns: [{ width: 1, elements: [table1] }, { width: 1, elements: [table2] }]`. Use when the source had a side-by-side pairing of compact KPI tables.
  - **Body left + tables stacked right** — `columns: [{ width: 1, elements: [body_text] }, { width: 2, elements: [table1, table2] }]`. Use when the source had a body paragraph with one or two supporting tables — the body sits in the left third, tables span the centre + right two thirds and stack vertically.
- **Limits** — Keep total `elements` (across all columns combined) to ≤6 per slide; beyond that, splitting the source slide is preferable. Each text block ≤80 words to stay legible after auto-layout.
- **Mode A / B usage** — Not applicable. Freeform is Mode C only.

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

1. **Construct the deck spec JSON in-memory.** Match the schema in [generate_deck.py](../../../deck-tool/generate_deck.py) `PARSE_SYSTEM` (around lines 742–869). Top-level fields: `deck_type`, `title`, `client`, `date`, `deck_label`, `slides[]`. Do **not** re-invoke the brief parser — write the JSON directly. (Skipping the parser is faster, deterministic, and exactly what the user has just approved.)

2. **Apply per-mode content rules:**
   - **Mode A** — Every copy field gets a placeholder string in square brackets. Use the exact patterns from §4.
   - **Mode B** — Author copy following all §1 brand rules and the per-slide-type limits. For missing source, use `[MISSING: short description]` as the field value so the user can spot gaps in the rendered slide.

3. **Save the spec** to `~/Desktop/deck_spec_last.json` using the Write tool. This makes re-iteration trivial (§8).

4. **Run the generator** (from the project root):

   ```bash
   python3 deck-tool/generate_deck.py --json ~/Desktop/deck_spec_last.json --no-upload
   ```

   `--no-upload` is mandatory. Never omit it.

5. **First-run dependency check** — if the run fails with `ModuleNotFoundError`, install once: `pip install -r deck-tool/requirements.txt`. (`google-auth-oauthlib` and `google-api-python-client` are not needed because we never upload.)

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
| `ModuleNotFoundError: python_pptx` | `pip install -r deck-tool/requirements.txt` |
| `ANTHROPIC_API_KEY` error | Only triggers if you call the brief parser. We don't — we write JSON directly. If it happens, you're invoking the script without `--json`. Re-check the command. |
| PPTX opens but fonts look wrong | Poppins and Kaisei Decol aren't installed on the viewing machine. Both are free on Google Fonts. Once uploaded to Google Slides, Slides serves them. |
| Footer missing on a slide that should have one | Likely an incorrect `type` value — verify against §4. |
| Slide has an unwanted Google Slides drop shadow after upload | Slides occasionally re-applies its default. Select the shape → Format options → Drop shadow → uncheck. Flag it to the user; if it's systemic, it's worth a fix in `generate_deck.py`'s `_no_shadow()` path. |
| Headline pair displays on one line stacked oddly | Headline or subline exceeds the word limit. Trim and re-run. |
| Mode C: `extract_pptx.py` errors on the source file | Confirm the file is a `.pptx` (not `.ppt` or `.key`). Old `.ppt` files must be re-saved as `.pptx` first. |
| Mode C: extracted image looks wrong shape in the new deck | The source image had a non-standard aspect ratio. Templates crop to fit. If preservation of the exact aspect matters, route that slide to `freeform` so the image gets a panel sized to the content area. |

---

## 10. Mode C — Reformat an existing .pptx

The user supplies an existing `.pptx`. The goal is **a brand-new TTA-locked deck where every source slide has been re-laid out in the closest-fitting TTA template, with copy preserved verbatim and embedded images carried across**. Pagination is 1:1 — slide N in equals slide N out.

### 10.1 Workflow at a glance

```
source.pptx
   │
   ▼   extract_pptx.py
extracted JSON  +  ~/Desktop/deck_extract_images/*
   │
   ▼   Claude (this skill) — §10.3 classification, §10.4 mapping
deck spec JSON  →  ~/Desktop/deck_spec_last.json
   │
   ▼   generate_deck.py --json … --no-upload
output.pptx     →  ~/Desktop/{CLIENT}_{TITLE}_{YEAR}.pptx
```

### 10.2 Run the extractor

Once the user confirms the source path (and the same Q&A from §3.1 — purpose, audience, client, deck label — even though copy is preserved, the **deck-level frame** still needs filling in):

```bash
python3 deck-tool/extract_pptx.py "<path/to/source.pptx>" --label <short_slug>
```

`<short_slug>` is a short kebab-case label used as a filename prefix for extracted images (e.g. `acme-q3`). Output:
- `~/Desktop/deck_extract_last.json` — slide-by-slide map with text blocks, tables, images, and speaker notes.
- `~/Desktop/deck_extract_images/<slug>_slide01_img01.png`, etc.

Read this JSON with the Read tool before classifying.

### 10.3 Classify each source slide to a TTA template

For each slide in the extracted JSON, decide the best-fit TTA template by inspecting its `text_blocks` (with `role_hint`/`max_font_pt` cues), `tables`, and `images`. Use this decision tree — top to bottom, first match wins:

1. **Slide 1 with the largest font size and minimal copy** → `cover`. If the source slide has a large background image (any image covering >60 % of the slide area), pass its path as `image_path` so the cover scrim renders the photo behind the title (§4.1).
2. **Final slide with action-style list items** (e.g. "Briefing", "Strategy", "Next steps") → `closing`.
3. **Single short title (≤6 words) on an otherwise empty slide, mid-deck** → `section`. If the source section had a large background image, pass `image_path` (§4.2).
4. **Single short headline + tiny supporting line, no other content, dark vibe** → `callout_dark`. Light vibe / philosophy line → `callout_light`.
5. **One big number + one short context line** → `stats`.
6. **Heading + one table, no body copy** → `full_page_data` with `table` (§4.17). The table goes full-width and column widths can be tuned via `col_widths` to fit content (e.g. a long "Event" column next to single-character flags wants `[5, 1.8, 1, 1, 1, 1]`). Do **not** route to the half-page `table` template in this case — it crops the table to the right half and wastes the left.
7. **Heading + body paragraph + one or more tables** → `freeform` with `columns` (§4.21). Recipe: `[{ width: 1, elements: [body] }, { width: 2, elements: [table1, table2, …] }]`. Body sits in the left third, tables stack on the right two thirds. If the source body is missing or sample/placeholder text, use a lorem ipsum block as a stand-in.
8. **Two compact tables side-by-side in source** → `freeform` with `columns: [{ width: 1, elements: [t1] }, { width: 1, elements: [t2] }]`. Preserves the original side-by-side pairing; never stack two side-by-side tables vertically.
9. **Calendar-grid table where filled cells signal activity** (organic content calendar, channel-by-week heatmap) → `full_page_data` with `highlight_filled: true` (§4.17).
10. **Calendar/grid table with repeating section-header rows** (e.g. a date-divider row every few rows) → `full_page_data` with `header_rows: [...]` (§4.17). Pass the zero-indexed row positions of the divider rows (positions within `rows`, not counting the top `headers`).
11. **A standalone large table that doesn't fit cases 6–10** → `table` (half-page) if it sits next to body copy; `full_page_data` if it dominates the slide.
12. **One full-width chart, diagram, or large screenshot with no other significant content** → `full_page_data`.
13. **3 phased steps with a time axis or numbering** → `timeline`. 4 steps → `timeline` (still 4).
14. **3 parallel pillars / services** → `content_3col`. 4 parallel → `content_4col`.
15. **Repeating 4-up scaffolds in source** (post-planning templates, weekly card grids, four near-identical structured blocks) → `content_4col`. Use a single structured body string per column with `·` separators (e.g. `"[Post Date] · [Topic] · [Description]. Platform(s): xxx. Format(s): xxx."`) — content_list's strict bullet caps will truncate this kind of fielded content.
16. **4 quadrants or non-sequential 2×2 comparison** → `content_2x2`.
17. **Multiple weekly/quarterly columns of short bullets** (≤4 bullets per column, ≤10 words each) → `content_list`.
18. **2–4 short labelled announcement blocks** (press targets, principles, value props) → `block_list`. The Mode C body cap on `block_list` is treated as a soft cap — if the source body runs to ~22–25 words and the slide is genuinely a labelled list of announcements, prefer `block_list` over `freeform` and let the longer body sit; only route to `freeform` when body genuinely exceeds ~30 words.
19. **Team intros with names + roles + photos** → `our_team` (extracted face photos are not re-used — auto-initials avatars are generated; mention this to the user).
20. **Heading + one supporting image** → `image_right_third` or `image_left_third` (match the source slide's image side).
21. **Heading + one chart/screenshot at equal weight** → `content_right_half` or `content_left_half`.
22. **Heading + 2–3 supporting evidence blocks** → `content_split`.
23. **Anything else (odd compositions, multi-image with text, hybrid layouts)** → `freeform` (§4.21).

When two templates both fit, prefer the more specific one (e.g. `image_right_third` over `content_split` when there's one image and short copy).

**Image filter (applies everywhere in this tree):** the extractor returns every embedded image, including tiny brand marks. Treat any image smaller than ~5 cm² (e.g. width × height < ~5) as a logo and ignore it — the templates draw the TTA logo automatically. Only images larger than that count as content imagery worth routing into an image-supporting template.

### 10.4 Map source content → template fields

Mapping rules — **never rewrite copy**:

- **Headline / subline**. If the source has one heading-like block, use it as `headline`. If it also has a smaller secondary line, use that as `subline`. If the source had only a single heading, **split it into a punchy `headline` + elegant `subline`** only by reading the existing punctuation/clause break — never invent new words. If a clean split isn't possible, place the whole line in `headline` and leave `subline` empty (acceptable; the template will render without it).
- **Body / blocks / columns / boxes / items**. Each remaining text block in the source maps to one field in the chosen template, in source reading order. Preserve wording verbatim.
- **Images**. Pass the absolute path from the extracted JSON as `image_path` (or as an `image` element in `freeform`). Don't reach for unrelated stock — only use what the source had. `cover` and `section` both accept an optional `image_path` and apply a brand-tinted scrim automatically, so source hero imagery on the opening slide and section dividers should be carried across whenever it exists (subject to the >5 cm² filter in §10.3).
- **Tables**. Pass `table.headers` + `table.rows` verbatim.
- **Speaker notes**. If `notes` is present in the extracted JSON, surface it to the user in the report (§10.6) — the generator doesn't render notes, but the user often wants to copy them across manually.

### 10.5 Eyebrow inference + over-limit handling

**Eyebrows.** Source decks rarely include them; the brand requires them on every slide except `cover`/`section`/`closing` (§1.7). For each slide that needs one, **propose** an `eyebrow_bold` (1–3 word category, ALL CAPS — e.g. `BRAND`, `STRATEGY`, `RESULTS`) and `eyebrow_regular` (2–5 word descriptor, ALL CAPS) inferred from the slide's content. Flag every inferred eyebrow with `(inferred)` in the mapping table (§10.6) so the user can correct before generation.

**Over-limit copy.** If a source field exceeds the chosen template's per-field cap (e.g. a body that runs to 80 words against the 35-word cap on `content_split`):

1. **Route that slide to `freeform` instead** — never truncate. This preserves all wording.
2. Note the swap in the mapping table with reason "body 80 words > 35-word cap".

Exception: `block_list` (cap 18 words) treats body length as a **soft** cap when the slide is genuinely a labelled-list of announcements / principles / press targets. Allow up to ~30 words per block before routing to `freeform`. Above ~30, switch.

**Banned vocabulary in source copy.** Per §1.5, never silently strip banned words from preserved copy. Flag them in the report so the user can decide whether to rewrite — Mode C does not edit copy on the user's behalf.

### 10.6 Present the mapping table for sign-off

Before running the generator, present a slide-by-slide mapping table the user can react to:

```
#   Source headline (first 40 chars)        →  TTA type           Notes
─────────────────────────────────────────────────────────────────────────
1   "Acme — pitch"                          →  cover              –
2   "The category is loud"                  →  callout_dark       eyebrow inferred: STRATEGY · category POV
3   "Who we are"                            →  content_split      3 right blocks mapped from source bullets
4   "Three services"                        →  content_3col       eyebrow inferred: SERVICES · what we do
5   "(no heading) photo + 110-word caption" →  freeform           body 110 words > caps; 1 image preserved
6   "Maya case study"                       →  content_right_half eyebrow inferred: PROOF · client results
7   "Our process"                           →  content_2x2        –
8   "Next steps"                            →  closing            items: Briefing, Strategy, Partnership
```

Also flag:
- **Inferred eyebrows** — list them so the user can correct any that read wrong.
- **Freeform fallbacks** — every slide routed to freeform, with the reason.
- **Banned vocabulary detected** — list of words + slide numbers, no edits.
- **Speaker notes detected** — slide numbers with non-empty notes.
- **Headline pair splits you made** — anywhere you decided where to break a single source line into headline + subline.

Wait for explicit user sign-off (mirrors §3.4). Accept edits.

### 10.7 Generate

Write the spec to `~/Desktop/deck_spec_last.json` and run the same command as Modes A/B:

```bash
python3 deck-tool/generate_deck.py --json ~/Desktop/deck_spec_last.json --no-upload
```

`--no-upload` is still mandatory. The output `.pptx` follows the same `{CLIENT}_{TITLE}_{YEAR}.pptx` naming pattern and lands on the Desktop.

### 10.8 Report to the user

After the file is saved, report:
- PPTX path.
- Google Slides upload instructions (same as Modes A/B).
- A written summary of every inferred eyebrow, every freeform fallback (with reason), every banned-vocab flag, every preserved speaker note, and any other deviations from the source that the user should know about.
- Reminder that auto-initials avatars are generated for `our_team` slides — original face photos are not carried across.
