---
brand: The Thoughtful Agency
version: 1.0
owner: Hayley Wood
last_updated: 2026-05-08
status: Approved (all 13 sections)
applies_to: All TTA design output across every channel
related:
  - deck-tool/deck-style-guide.md   # deck-specific implementation detail
  - .claude/commands/brief.md       # brief intake tool
  - .claude/commands/deck.md        # deck generator tool
status_legend:
  approved: Reviewed and signed off by Hayley
  draft: Held intentionally as forward-looking notes (§10.9 Web, §13 templates)
---

# The Thoughtful Agency — Design System

This is the canonical brand and design reference for The Thoughtful Agency (TTA). It applies to every piece of work the agency produces — decks, ads, EDMs, social, web, print, internal docs — across every channel.

When a tool, designer, or AI assistant needs to make a branded thing, the answer is here. If a rule conflicts with another file, this file wins.

> All 13 sections have been reviewed and approved (2026-05-08). The single remaining `[DRAFT]` flag is on §10.9 Web — kept as forward-looking notes for if/when TTA adds web work. Template items in §13 also remain flagged as "not yet created".

---

## 1. Brand foundation

### Essence
The Thoughtful Agency is a digital creative and growth partner for considered brands. We work with companies that care about how they show up — visually, verbally, commercially — and we help them grow without losing what makes them theirs.

### Positioning
**Thoughtful growth for brands that refuse to look like everyone else.** We pair restraint with rigour: clean creative, tested ideas, measurable outcomes.

### Brand attributes
Three words describe everything we make and say:

- **Thoughtful** — every choice has a reason; we don't decorate.
- **Refined** — clarity beats cleverness; remove until it can't be removed.
- **Confident** — we make decisions and stand behind them; no hedging.

### Audience
Founder- and brand-led businesses (typically e-commerce, lifestyle, premium consumer) whose teams care about craft but need a partner to scale paid, organic, and creative output without diluting brand.

### Brand promise
You will recognise our work because it is quieter, clearer, and more confident than the work around it — and it will perform.

### Tagline
**LET'S MAKE IT THOUGHTFUL** — appears on closing slides and sign-offs. Always all caps, with the final word bolded.

---

## 2. Verbal identity — voice & tone

### Voice principles
Voice is constant across everything we write. Tone shifts.

1. **Direct, not curt.** We say what we mean in the fewest words it takes. We don't pad with adverbs ("really", "very", "incredibly") or filler ("just", "simply", "actually").
2. **Confident, not loud.** We don't shout. No exclamation marks in client-facing copy. No hype words ("game-changing", "revolutionary", "next-level").
3. **Human, not corporate.** Contractions are fine (we're, don't, it's). Jargon is not. If a marketing word would make a non-marketer wince, replace it.
4. **Specific, not vague.** Numbers, names, examples. "42% lower CAC" beats "significantly improved efficiency".

### Tone by context

| Context | Tone shift | Example |
|---|---|---|
| Pitch deck | Poised, certain | "Premium / **jewellery brand.**" |
| Strategy / proposal | Analytical, structured | "Three gaps. Three responses." |
| Client report | Plain, evidence-led | "Spend held. CTR up 18%. CPA flat." |
| Paid ad copy | Punchy, single idea | "Linen. Not a uniform." |
| EDM | Conversational, warm | "We made something we think you'll like." |
| Organic social caption | Light, human | Sentence case, no hashtag spam |
| Internal docs | Plain, scannable | Bullet over paragraph |

### Words we use
*growth · craft · considered · clarity · evidence · test · scale · build · ship · refine · loop · thoughtful*

### Words we avoid
*synergy · leverage · unlock · disrupt · revolutionary · game-changing · best-in-class · world-class · seamless · curated (overused) · journey (use "path" or "process") · solutions · ROI-driven (just say the number)*

### Writing rules
- **Sentence case** everywhere except: cover titles, section dividers, eyebrow labels, footers, the tagline.
- **No exclamations** in client-facing copy. One per quarter, internal only, allowed for celebration.
- **Oxford comma:** yes.
- **Numerals over words** for any quantity above nine, and always for percentages, currency, time, and dates.
- **Currency:** include the symbol, no decimal unless cents matter (`$12,000` not `$12,000.00`).
- **Dates:** `8 May 2026` for prose; `2026-05-08` for filenames and metadata.
- **No emoji** in client-facing copy. Internal only.
- **Em dash** with spaces — like this — for asides.
- **Lists:** parallel construction, no terminal punctuation on bullets unless they're full sentences.

### Headline patterns (visual + verbal)
The two-line headline is a verbal pattern, not just a typographic one. **Poppins Bold always comes first, Kaisei Decol second:**

```
Poppins Bold           → line 1: punchy, direct statement (no closing dot)
Kaisei Decol + .       → line 2: elegant elaboration, closed by the blue full stop
```

Examples (the closing period on line 2 renders blue, in Poppins Bold weight):
- **E-commerce growth** *thoughtfully delivered.*
- **Test. Learn. Scale. Repeat** *our growth loop.*
- **Premium** *jewellery brand.*

Both lines sentence case. The blue full stop **closes line 2** — it ends the whole headline pair. Line 1 (Poppins Bold) does not take a closing dot; it sets up, line 2 closes.

**Glyph specifics:** the brand mark is a regular period (`.`) **typeset in Poppins Bold** and rendered in `#2B35F5`, sitting at the baseline. Even though the period lives at the end of a Kaisei line, the character itself is set in Poppins Bold so it carries visual weight against the lighter Kaisei text. Never substitute the Unicode middle dot (`·`, U+00B7). See §6 for full glyph rules.

**Scope of the pairing:** Poppins + Kaisei is reserved for **stand-alone H1 / display headlines** that sit on their own surface (cover slides, hero panels, full-page openers). The pairing is **never** used with numbered or bulleted headings — those use Poppins Bold alone (see §5).

---

## 3. Logo system

### Versions
- `logo-black.png` — for light backgrounds (`#F5F5F3`, `#FFFFFF`)
- `logo-white.png` — for dark backgrounds (`#141414`, `#0D0D0D`, photography overlays)

Asset location: `deck-tool/assets/logo-{black,white}.png`

### Placement
- **Default:** top-left
- **Cover/section slides:** `left = 0.5 cm, top = 0.4 cm, width = 1.6 cm`
- **Web headers, EDM:** equivalent proportional placement — top-left, with clear space (see below)
- **Never:** centred, bottom-aligned, or floating mid-canvas

### Clear space
Minimum clear space around the logo on all sides = **half the logo's width**. Nothing — including type, imagery edges, or graphic elements — enters this zone.

### Minimum size
- **Digital:** 80px wide minimum (web), 1.0 cm (print/slides)
- **Favicon / app icon:** use a separate optimised mark, not the full logo

### What never happens to the logo
- No recolouring outside black/white
- No stretching, skewing, or rotating
- No drop shadows, outlines, glows, gradients
- No placing on busy or low-contrast imagery (always use the dark-overlay rule from §7)
- No adding a tagline, URL, or social handle lockup beneath the logo
- No partial cropping or "creative" cut-offs
- No animation beyond a clean fade in/out

### Where the logo appears (and doesn't)
**Appears:** cover slides, section dividers, EDM headers, website header, business documents header, social profile avatars.

**Does not appear:** content slides (avoids visual noise), callout slides, table slides, closing slides, or anywhere it would compete with the headline.

---

## 4. Colour

The full palette. Use only these hex values — **no new colours, ever**.

| Name | Hex | RGB | Role |
|---|---|---|---|
| **Near-black** | `#141414` | 20, 20, 20 | Dark backgrounds; primary text on dark surfaces |
| **Black** | `#0D0D0D` | 13, 13, 13 | Body text and headings on light surfaces |
| **Off-white** | `#F5F5F3` | 245, 245, 243 | Primary light background |
| **White** | `#FFFFFF` | 255, 255, 255 | Text on dark surfaces; table header text |
| **Blue (accent)** | `#2B35F5` | 43, 53, 245 | Eyebrow highlight, blue dot, single-word emphasis, callout accents |
| **Card grey** | `#EBEBEB` | 235, 235, 235 | Card/box fills on content surfaces |
| **Table header** | `#1A1A1A` | 26, 26, 26 | Table header row background |
| **Table row alt** | `#F7F7F7` | 247, 247, 247 | Alternating table row background |
| **Mid grey** | `#888888` | 136, 136, 136 | Card numbers, secondary labels |
| **Footer grey** | `#666666` | 102, 102, 102 | Footer text on light backgrounds |

### Use rules
- **Blue is accent only.** Never body text. Never large fills. Limit: one accent moment per surface.
- **Backgrounds alternate.** In sequences (decks, social carousels, EDMs with multiple sections), alternate dark (`#141414`) and light (`#F5F5F3`) to create rhythm. Never stack more than three light surfaces in a row without a dark divider.
- **Gradients are forbidden.** Solid fills only.
- **No off-palette greys.** Use the documented greys; don't introduce new ones for "softness".

### Accessibility — contrast pairings
WCAG contrast checked against the palette. AA = 4.5:1 for body text, 3:1 for large text. AAA = 7:1 for body.

| Foreground | Background | Ratio | Use for |
|---|---|---|---|
| `#0D0D0D` Black | `#F5F5F3` Off-white | 18.5:1 | Body text on light — AAA |
| `#0D0D0D` Black | `#FFFFFF` White | 19.6:1 | Body text on white — AAA |
| `#FFFFFF` White | `#141414` Near-black | 18.4:1 | Body text on dark — AAA |
| `#FFFFFF` White | `#0D0D0D` Black | 19.6:1 | Body text on black — AAA |
| `#2B35F5` Blue | `#F5F5F3` Off-white | 6.4:1 | Accent on light — AA body, AAA large |
| `#2B35F5` Blue | `#FFFFFF` White | 6.8:1 | Accent on white — AA body, AAA large |
| `#FFFFFF` White | `#2B35F5` Blue | 6.8:1 | Reversed-out CTA — AA body |
| `#666666` Footer grey | `#F5F5F3` Off-white | 5.0:1 | Footer text on light — AA only |
| `#888888` Mid grey | `#F5F5F3` Off-white | 3.4:1 | **Large text or non-essential only** |

**Rule:** body copy must always meet AA. Footer/secondary labels may use AA-large only.

---

## 5. Typography

### Font system

| Role | Font | Weight | Use |
|---|---|---|---|
| Display (cover, section, callout) | **Poppins** | Bold 700 | Loud, structural type; numbered/bulleted headings |
| Headline line 1 (punchy) | **Poppins** | Bold 700 | The punchy, direct opening of every headline pair (no closing dot) |
| Headline line 2 (elegant + brand-mark dot) | **Kaisei Decol** + Poppins dot | Reg 400 + Bold 700 | The elaboration that follows line 1; closes with a blue full stop styled in Poppins Bold |
| Body, captions, footers | **Poppins** | Regular 400 | Everything else |
| Labels, eyebrows | **Poppins** | Bold 700 | ALL CAPS, small |

Both fonts are free on Google Fonts and render natively in Google Slides and most web stacks — no font substitution should occur.

### Type scale

| Element | Size | Font · Weight · Notes |
|---|---|---|
| Cover / display title | 60pt | Poppins Bold |
| Section divider title | 48pt | Poppins Bold |
| Oversized stat | 44pt | Poppins Bold + Kaisei Decol (paired) |
| Callout headline | 36pt | Poppins Bold / Kaisei Decol |
| Headline line 1 (punchy, no closing dot) | 28pt | Poppins Bold |
| Headline line 2 (elegant elaboration + blue full stop) | 28pt | Kaisei Decol Regular · dot in Poppins Bold |
| Card / block heading | 12–14pt | Poppins Bold |
| Body text | 10pt | Poppins Regular |
| Card body | 10pt | Poppins Regular |
| Eyebrow label | 8pt | Poppins Bold · ALL CAPS · **letter-spacing 0.16em** |
| Caption | 9pt | Poppins Regular |
| Footer | 5pt | Poppins Regular · ALL CAPS · letter-spacing 0.14em |

Equivalent web sizing: scale proportionally from 16px base. Body ≈ 16px / 1.6 line-height.

### Web font fallbacks
If Poppins or Kaisei Decol fails to load:
```
font-family: "Poppins", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
font-family: "Kaisei Decol", Georgia, "Times New Roman", serif;
```

### The headline pairing rule
Every stand-alone H1 / display headline uses the two-line system. **Poppins Bold always comes first:**

```
Poppins Bold           ←  line 1: punchy, direct (no closing dot)
Kaisei Decol + .       ←  line 2: elegant elaboration, closed by the blue full stop
```

Both lines are sentence case. The blue full stop closes line 2 — a regular period (`.` in `#2B35F5`) typeset in **Poppins Bold weight** (even though it sits at the end of a Kaisei line) so it carries visual weight as the brand mark. It's a brand signature. Never substitute the Unicode middle dot (`·`). See §6 for glyph rules.

**When the pairing is used:**
- Cover slides
- Section-divider slides (where the title stands alone)
- Hero panels on web / EDM
- Full-page openers — anywhere the headline is the only typographic moment on the surface

**When the pairing is NOT used:**
- Numbered headings (e.g. `01 Brand foundation`)
- Bulleted headings
- Section sub-titles or in-flow content headings
- Any heading sharing visual weight with surrounding type

For all those cases, use **Poppins Bold alone** (sentence case for content headings; ALL CAPS for deck section-divider titles per §10.1).

### Headlines live in one text box — never two stacked
**Construction rule for every headline:** the entire headline — whether single line, wrapped, or a two-line pair — is built inside **one text frame / one container**, never two separate boxes stacked on top of each other.

Why it matters:
- A wrapped headline pushes its second line down naturally instead of overflowing past a fixed-height box
- A headline pair (Poppins Bold line 1 + Kaisei line 2 + brand-mark dot) holds together as a single typographic unit — kerning, leading, and the closing dot all behave correctly
- Editing in PowerPoint, Google Slides, or any web layout stays simple — one element to move, resize, or restyle

Applies to: cover titles, section divider titles, callout headlines, every two-line headline pair, stat + context pairs, closing intros and action items.

**Implementation:** in PowerPoint / python-pptx use a single `_box(...)` / `text_frame` with multiple `paragraphs`. In Figma, group line 1 and line 2 inside one auto-layout text node. On web, use a single `<h1>` / `<h2>` with a `<br>` or stacked spans — never two adjacent elements that happen to look like a pair.

### Eyebrow labels
Small caps above headlines and inline before block body copy:

```
BLUE BOLD PART   regular part
```
- 8pt Poppins, ALL CAPS, letter-spacing 0.16em, no punctuation between parts
- First word/category: `#2B35F5` blue, bold
- Second word: black/white, regular
- Common inline labels in blocks (followed by `:`): `TAKEAWAY:`, `OPPORTUNITY:`, `THE THOUGHTFUL WAY:`, `CONTEXT:`

### Capitalisation rules

| Element | Case |
|---|---|
| Cover title, section divider title | ALL CAPS |
| Eyebrow label, footer text | ALL CAPS |
| Tagline final word | ALL CAPS + bold |
| Slide headline, subline | Sentence case |
| Card headings, body | Sentence case |
| Buttons / CTAs | Sentence case |

### Tracking, leading, alignment defaults
- **Tracking (letter-spacing):**
  - Default: `0`
  - **Eyebrow labels (ALL CAPS, 8pt):** `0.16em`
  - **Footer text (ALL CAPS, 5pt):** `0.14em`
  - Never negative.
- **Leading (line spacing):**
  - **All headings — single line spacing (`1.0×` / 100%).** Applies to: cover titles, section divider titles, callout headlines, both lines of a headline pair, card and block headings, stat numbers, closing intro and action items. No extra leading.
  - **Body:** `1.5–1.6×`.
- **Paragraph spacing on headings — zero.** Every heading paragraph has `space-before: 0` and `space-after: 0`. The two lines of a headline pair sit directly on top of each other with no gap between them; the rhythm comes from the font-size contrast and the colour of the brand-mark dot, not from extra vertical space.
- **Alignment:** left-aligned by default. Centred only on cover, section divider, and closing slides. No justified text.
- **Italics:** avoid. Used only for genuine titles (publications, films, ships) or foreign-language convention.

---

## 6. Iconography & symbols

### Default rule: no decorative icons
TTA's design system is built on typography, colour, and white space. Decorative icons, illustrations, and ornaments are not used.

### When functional icons are allowed
Only when they replace text in a constrained UI: navigation, controls, status indicators (web, app, complex dashboards). Never used as decoration in marketing collateral.

**Style spec for functional icons:**
- Stroke-based, **1.5pt weight**, rounded caps and joins
- Monochrome — match the surrounding text colour (`#0D0D0D` or `#FFFFFF`)
- Geometric, not figurative
- 24×24px or 16×16px grid
- No fills, no gradients, no two-tone

### The blue full stop — our one ornament
The single recurring symbol in the brand: a **full stop** (`.`), positioned at the **baseline** like any period, rendered in `#2B35F5`.

**Typesetting:** the period itself is always set in **Poppins Bold weight** — regardless of the line it sits on. In the standard headline pair (Poppins Bold line 1 + Kaisei line 2), the brand mark closes line 2. The surrounding line-2 text is Kaisei Decol Regular, but the closing period switches font and weight (Poppins Bold) so it carries proper visual weight as the brand mark.

**Glyph clarity:** the brand mark is a regular period character (`.`, U+002E). It is **not** the Unicode middle dot (`·`, U+00B7), which sits mid-height and is the wrong shape. Some older drafts of the deck system used the middle dot as a typographic placeholder — replace any occurrence you find with a baseline period.

**Where it appears:** only at the end of the **Kaisei line (line 2)** of a headline pair. It closes the whole pair. Never decorative, never floating, never used outside this role. Line 1 (Poppins Bold) never takes the brand-mark dot.

**Note on prose separators:** the middle dot character (`·`) may appear in this document, in `brief.md`, and in command-line output as a typographic separator between list items (e.g. `EDM · Meta · TikTok`). That is a separator, not the brand mark. The brand mark is always a baseline period in `#2B35F5`.

### Emoji
Not used in client-facing creative. Permitted only in internal Slack, Notion comments, and casual team comms.

---

## 7. Photography & imagery

### Treatment
- **Default:** desaturate to B&W or near-B&W. Maintains the typographic, clean feel across decks, social, EDM, and web.
- **Tonal range:** keep mid-tones rich; avoid blown highlights and crushed blacks.
- **Grain, filters, overlays:** none. The only allowed overlay is a flat dark layer (`#141414` at 40–60% opacity) on cover photos to ensure white text remains legible.

### When colour photography is allowed
- Product shots where the colour of the product is the point (jewellery, food, fashion campaigns).
- Client-supplied campaign assets that are already on-brand for the client.
- **Never** as a brand-led aesthetic moment — colour photos are utility, not style.

### Subject framing
- **People photos:** circular crop, equal size, arranged in a row with name and role below. Used on team/about slides.
- **Product / scene photos:** full-bleed where possible. Portrait or square crops work best in right-panel content slides (~12 × 11 cm).
- **Cover photography:** full-bleed, dark, with the dark-overlay rule applied — title sits bottom-left in white.

### Stock vs commissioned
- **Prefer commissioned or client-owned.** Stock photography is a fallback.
- **If using stock:** Unsplash, Pexels (free), or licensed (e.g. Adobe Stock) only. Always desaturate. Avoid the obvious stock clichés (handshake, lightbulb, suited people pointing at screens).

### Image quality
- **Print:** 300 DPI minimum at output size.
- **Web / social / EDM:** 72 DPI, optimised (WebP or compressed JPG). Hero images ≤ 300 KB; thumbnails ≤ 60 KB.
- **Aspect ratios per channel:** see §10.

### Anti-patterns
- No drop shadows on images
- No rounded corners on photography (except the circular people-crop)
- No borders or frames
- No collage layouts (one image per surface, unless using the team-row pattern)
- No text baked into images — text is always a layer above

---

## 8. Motion & animation

### When animation is allowed
- Paid social (Meta, TikTok, Instagram Reels) where format demands it
- Display ads where animation is part of the format spec
- EDM hero animations (animated GIF only, file-size aware)
- Web micro-interactions (hover states, scroll reveals)

### Principles
- **Subtle, functional, restrained.** Animation serves the content; it isn't decoration.
- **One movement per surface.** Never multiple competing animations.
- **Linear or ease-out** easing curves. No bounces, no springs.
- **Cuts and fades, not transitions.** No spins, slides, flips, or "creative" transitions.

### Duration defaults
- Micro-interactions (hover, focus): 150–200ms
- Reveals, fades: 300–500ms
- Loop animations (display ads, GIFs): 12–15 seconds total, two cycles maximum

### File-size discipline
- **Display ads:** ≤ 150 KB (Google Display standard)
- **EDM GIFs:** ≤ 1 MB; fallback static frame must be visually complete
- **Social videos:** under platform limits; never over 30 seconds for organic

---

## 9. Layout & space

### White-space philosophy
- Every surface has **one clear focal point** — headline, stat, or image.
- **Maximum 60% text fill** of any surface. Generous negative space is the brand.
- Headings sit in the **lower 40%** on cover/section surfaces; the **upper 30%** on content surfaces.

### Grid principles
- Left-aligned default. Asymmetry is fine; centred layouts are reserved for cover, section divider, and closing surfaces.
- Two-panel layouts: left = headline + context; right = supporting blocks (max 3).
- Three- and four-column layouts: equal-width cards, never mixed widths.

### Hierarchy
One clear primary, one secondary, one tertiary. Body copy and labels support — they don't compete.

### Content density limits
- **Maximum 3 right-side blocks** per split layout
- **Maximum 4 bullets** per list
- **Maximum 50 words** per body block
- **Headline:** 6 words max
- **Subline:** 5 words max
- If content exceeds these, **split across two surfaces** rather than reduce font size

### Spacing & padding
- **Card / box internal padding:** 0.28 cm on all sides (deck system)
- **Web equivalent:** 16px / 24px / 32px scale; use the smaller for cards, larger for sections
- **Vertical rhythm:** consistent gap between content blocks (0.25 cm decks, 24px web)

### Multi-line title alignment
When a heading or title wraps onto multiple lines, any adjacent element (section number, icon, badge, eyebrow) must align vertically with the **top of the first line of the title** — never the baseline of the last line.

In practice, for numbered headings:

```
01  Brand foundation
    (wraps here onto a second line)
```

The "01" sits aligned to the top of "Brand foundation", regardless of how many lines the title takes. Use `align-items: flex-start` (or equivalent) on the heading container; never `flex-end` or `baseline`.

### Drop shadows — never
**Drop shadows are never used on anything, anywhere, in any type of content.** This rule is absolute and has no exceptions.

Scope: every channel, every surface, every element:
- No drop shadows on type — display, headlines, captions, video subtitles, ad copy
- No drop shadows on UI — buttons, cards, panels, badges, pills, modals
- No drop shadows on imagery — photography, illustrations, product shots
- No drop shadows on logos
- No drop shadows on charts, icons, or any graphic element

**Why:** the brand reads through restraint. Drop shadows simulate depth and decoration — both of which the system rejects in favour of typography, solid colour, and white space. If contrast or legibility is a concern, the answer is one of: a solid panel behind the element, a colour change, or a layout change — never a shadow.

**Common substitutes** (when legibility is genuinely a problem):
- **Text on busy video / imagery** → place the text on a solid panel or banner (e.g. `#141414` at 80–100% opacity)
- **Card depth on web** → use a 1px solid border in `#EBEBEB`, never a shadow
- **Buttons** → solid blue fill (`#2B35F5`) carries enough weight without any shadow

Glows, outer strokes, inner shadows, embossing, and any other simulation-of-depth effects fall under the same rule. All forbidden.

### Deck-specific layout details
See `deck-tool/deck-style-guide.md` for cm dimensions, margins, logo placement specifics, and per-slide-type implementation.

---

## 10. Channel rules

Each channel inherits everything above. This section adds channel-specific rules only.

### 10.1 Decks
Full implementation in `deck-tool/deck-style-guide.md`. High-level:
- 25.4 × 14.29 cm widescreen 16:9
- Twelve slide types (cover, section, callout dark/light, content split, content 3-col / 4-col, content 2×2, content list, stats, table, closing)
- Logo on cover and section dividers only
- Footer on content/callout dark/stats/table; not on cover/section/callout light/closing
- Tagline closes every deck: `LET'S MAKE IT THOUGHTFUL`

### 10.2 EDM
- **Width:** 600px recommended (always show briefed vs recommended in `/brief`)
- **Hero image:** 600 × 300px recommended
- **Image:text ratio:** keep below 40% image to satisfy spam filters
- **Headline:** Kaisei Decol Regular, sentence case
- **CTA:** Poppins Bold, blue accent or reversed-out on dark block
- **Mobile-first:** single column, 14px+ body
- **Dark-mode aware:** test on Apple Mail dark mode; avoid transparent PNGs that disappear on dark backgrounds
- **Subject line:** plain, specific. No emoji, no all caps, no "Re:" tricks.

### 10.3 Paid social — Meta / Instagram
Designer-only scope (per `/brief`): on-asset copy only. Ad-level primary text, headline, description are media-team responsibility.

- **Feed:** 1080 × 1080 or 1080 × 1350 (recommend 4:5 for organic reach)
- **Stories / Reels:** 1080 × 1920 (9:16)
- **Landscape:** 1200 × 628
- **Static or animated** — confirm in brief; if animated, see §8
- **On-asset copy:** headline (≤ 6 words), sub-text (≤ 10 words), CTA
- **Safe zones:** top 250px and bottom 250px on 9:16 — keep critical text out (covered by platform UI)

### 10.4 Paid social — TikTok
- **Aspect ratio:** 9:16 (1080 × 1920) — always
- **Sound:** design for sound-on; caption everything for sound-off viewers
- **Duration:** 9–15s for paid; up to 30s for organic
- **Hook:** first 3 seconds must contain the headline or visual hook
- **Captioning:** Poppins Bold, white text placed on a **solid `#141414` panel / banner** (80–100% opacity) for legibility — never a drop shadow, stroke, or glow. See §9 *Drop shadows — never*.
- **Safe zones:** top 130px and bottom 480px — heavy UI overlay

### 10.5 Display ads (Google Display)
- **Standard sizes:** 300×250, 728×90, 160×600, 300×600, 320×50, 468×60
- **Static or animated** — if animated, ≤ 15 seconds, ≤ 3 loops, ≤ 150 KB
- **Headline:** ≤ 5 words, Poppins Bold or Kaisei Decol Regular
- **CTA:** always present, blue accent fill or reversed-out
- **Logo:** always visible — top-left or bottom-right
- **Static fallback frame:** required for every animated set

### 10.6 Organic Instagram
- **Feed:** 1080 × 1080 or 1080 × 1350
- **Stories / Reels:** 1080 × 1920
- **Tile system:** plan in 3-tile or 9-tile groups so the grid composes
- **Carousels:** 3–10 slides; first slide is the hook, last slide is the CTA
- **Captions:** sentence case, no hashtag spam (max 5 relevant tags), no emoji storms

### 10.7 Website banners
- **Sizes:** confirm in brief — no universal standard, flag as `[MISSING]` if not briefed
- **Animation:** match site convention; ≤ 5 seconds, single loop
- **CTA:** always present; URL in brief
- **Responsive:** design at desktop, confirm mobile crop won't lose critical content

### 10.8 Pitch decks (as a brief input — separate from /deck output)
- **Software:** Google Slides or PowerPoint (Google Slides preferred)
- **Slide count:** 10–15 typical
- **Brand guidelines:** apply this document plus `deck-style-guide.md`

### 10.9 Web (if/when applicable) `[DRAFT]`
- **Base font size:** 16px; body 16px / 1.6 line-height
- **Container max-width:** 1200px desktop; 90% mobile
- **Buttons / blue pill CTAs:** sentence case, 14–16px Poppins Bold, 12px vertical / 24px horizontal padding, no rounded corners or 4px radius max. **Never wraps to two lines** — see CTA rule below.
- **Forms:** single column, labels above fields, no floating labels
- **Hover states:** subtle — colour shift or underline, never scale or drop-shadow

#### Blue pill CTAs — never wrap
A CTA (any button, pill, or call-to-action element — paid ad, EDM, web, deck) must **always fit on a single line**. If the copy is long enough that the CTA would wrap to two lines at the intended width, the answer is **shorter copy**, not a wider button or a smaller font.

Recommended length: **2–4 words**, never more than 5. Examples that fit:
- "Book a call"
- "See the work"
- "Read the case study"
- "Start a project"

If a brief specifies copy that would wrap, push back with a shorter alternative before designing the button.

---

## 11. Accessibility & inclusion

### Colour & contrast
See §4 for the verified contrast pairings. Body copy must always meet WCAG AA (4.5:1). Large text and footer copy may use AA-large (3:1).

### Font sizing minimums
Anchored to the canonical sizes in §5 Typography. Nothing renders smaller than these floors.

- **Body copy:** 10pt decks · 16px web · 14px EDM
- **Card body:** 10pt decks · 14px web
- **Caption:** 9pt decks · 12px web
- **Eyebrow label:** 8pt decks · 12px web (always ALL CAPS with 0.16em letter-spacing)
- **Footer:** 5pt decks · 10px web (always ALL CAPS with 0.14em letter-spacing) — the absolute floor; verify legibility on every output
- **Touch targets (web / mobile):** 44 × 44px minimum

### Alt text
- Every meaningful image gets alt text written as a complete sentence describing the content and purpose
- Decorative images (very rare in our system): `alt=""`
- Logos: `alt="The Thoughtful Agency"`
- Charts/graphs: describe the data takeaway, not the chart type

### Inclusive imagery
- Reflect a range of skin tones, ages, body types, and abilities — not as tokenism, but as a default
- Avoid imagery that reinforces stereotypes (gendered tools, sectoral clichés)
- Caption people by role, not appearance

### Inclusive language
- Gender-neutral by default ("they", "the team", "everyone")
- Avoid "guys" in client-facing copy
- Disability: person-first language unless community preference says otherwise
- "Master/slave", "blacklist/whitelist": use clearer alternatives ("primary/replica", "blocklist/allowlist")

---

## 12. Don'ts — anti-patterns

If you're tempted to do any of these, you're off-brand. Stop.

### Visual
- No gradients
- **No drop shadows — anywhere, in any content, no exceptions** (see §9). Includes inner shadows, outer glows, strokes, embossing, and any other simulation-of-depth effect.
- No decorative icons or illustrations
- No off-palette colours — including "almost the same" greys
- No stretched, skewed, or recoloured logos
- No rounded corners over 4px (web) or any rounded corners on photography
- No collage layouts or competing imagery
- No filters, grain, or "creative" photo treatments beyond desaturation
- No spinning, bouncing, flipping animations

### Typographic
- No fonts outside Poppins and Kaisei Decol
- No italics for emphasis
- No underlined text (except hyperlinks on web)
- No exclamation marks in client-facing copy
- No double spaces after full stops
- No "creative" headline alignments — left-aligned default, centred only on cover/section/closing
- No mixed sentence case + ALL CAPS in the same headline
- **No Poppins + Kaisei pairing on numbered, bulleted, or in-flow headings** — the pairing is reserved for stand-alone H1 / display titles only (§5)
- **No Kaisei Decol before Poppins Bold** in a headline pair — Poppins Bold always comes first
- **No blue pill CTA wrapping** — copy must fit a single line; shorten the copy before widening the button (§10.9)

### Verbal
- No jargon ("synergy", "leverage", "unlock", "disrupt")
- No hype words ("game-changing", "revolutionary", "world-class")
- No emoji in client-facing copy
- No exclamation marks (see above — internal celebration only)
- No vague claims without a number ("significantly improved", "huge growth")
- No filler ("really", "very", "just", "simply")

### Logo / layout
- Logo never centred, never bottom-aligned, never on busy imagery without the dark overlay
- Footer never on cover, section divider, callout light, or closing surfaces
- Tagline never anywhere except closing slides and brand sign-offs

---

## 13. Governance & assets

### Owner & contact
**Hayley Wood** — owns this document. All exception requests, additions, and version changes route through her.

### How to request an exception
1. Note the rule being broken and why
2. Submit before delivery, not after
3. Default answer is "no" — exceptions require a business reason, not an aesthetic preference

### Versioning
- Update the `version` and `last_updated` fields in the frontmatter on every change
- Major version bump (1.0 → 2.0) for any change to colour, type, logo, or voice principles
- Minor version bump (1.0 → 1.1) for additions, clarifications, channel rule updates

### Changelog
| Version | Date | Change | Owner |
|---|---|---|---|
| 1.0 | 2026-05-08 | Initial design system — drafted by consolidating the previous deck style guide and adding voice, logo rules, photography, motion, channels, accessibility, governance | Hayley |
| 1.0 | 2026-05-08 | Reviewed and approved (all 13 sections). Key refinements during review: brand attributes finalised as *Thoughtful · Refined · Confident*; headline-pair order flipped (Poppins Bold line 1, Kaisei line 2, blue full stop closes line 2 in Poppins Bold weight); pairing scope narrowed to stand-alone H1 titles only; type scale updated (cover 60pt, section 48pt, callout 36pt, body 10pt, eyebrow 8pt + 0.16em, footer 5pt + 0.14em); drop-shadow rule made absolute with no exceptions; blue-pill-CTA-no-wrap rule added; multi-line title alignment rule added; accessibility minimums anchored to §5 sizes | Hayley |

### Source assets
| Asset | Location |
|---|---|
| Logos (black, white) | `deck-tool/assets/logo-{black,white}.png` |
| Deck implementation spec | `deck-tool/deck-style-guide.md` |
| Deck generator code | `deck-tool/generate_deck.py` |
| Brief tool | `.claude/commands/brief.md` |
| Deck tool | `.claude/commands/deck.md` |
| Brand fonts | Google Fonts — [Poppins](https://fonts.google.com/specimen/Poppins), [Kaisei Decol](https://fonts.google.com/specimen/Kaisei+Decol) |

### Templates (to build / link)
- [ ] EDM master template `[DRAFT — not yet created]`
- [ ] Social tile templates (Feed, Stories, Reels) `[DRAFT — not yet created]`
- [ ] Web component library `[DRAFT — not yet created]`
- [x] Deck template — programmatically generated via `/deck`

### Using this document with Claude
The authority chain (top to bottom):

1. **Skill (active):** `~/.claude/skills/tta-brand/SKILL.md` — bundles this entire design system and auto-loads anywhere Skills are recognised (Claude Code, Cowork, Claude.ai). This is the **top authority** for TTA branding across every Claude product.
2. **Claude Code:** also auto-loads via `CLAUDE.md` reference in the Creative Brief project root (or `@design.md` inline).
3. **Claude.ai (Chat) / Cowork:** the Skill handles this; no need to attach `design.md` to individual conversations.

**When you update `design.md`:** re-sync the Skill by overwriting the design-system section of `~/.claude/skills/tta-brand/SKILL.md` with the new content (the Skill file embeds a copy for cross-product portability — it does not reference `design.md` by path, since the path isn't reachable from Cowork or Chat).

---

*End of design system. If something isn't covered here, default to the brand attributes: **Thoughtful · Refined · Confident**.*
