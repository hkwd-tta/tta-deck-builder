#!/usr/bin/env python3
"""
TTA Deck Generator — The Thoughtful Agency
Turns a free-form brief into a branded .pptx, then uploads to Google Slides.

Usage:
  python generate_deck.py "Your brief text here"
  python generate_deck.py --file brief.txt
  python generate_deck.py --json ~/Desktop/deck_spec_last.json
  cat brief.txt | python generate_deck.py
  python generate_deck.py "..." --no-upload
"""

import sys, os, json, re, argparse
from pathlib import Path
from datetime import datetime
from typing import Optional

from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree

import anthropic

# ═══════════════════════════════════════════════════════════════════════
# BRAND CONSTANTS
# ───────────────────────────────────────────────────────────────────────
# Canonical source: ../design.md (colour, type) and ./deck-style-guide.md
# (slide dimensions, grid). Keep these constants in sync if either changes.
# ═══════════════════════════════════════════════════════════════════════

SLIDE_W = Cm(25.4)
SLIDE_H = Cm(14.29)

BLACK    = RGBColor(0x0D, 0x0D, 0x0D)
DARK     = RGBColor(0x14, 0x14, 0x14)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
OFFWHITE = RGBColor(0xF5, 0xF5, 0xF3)
BLUE     = RGBColor(0x2B, 0x35, 0xF5)
CARD     = RGBColor(0xEB, 0xEB, 0xEB)
TABLE_H  = RGBColor(0x1A, 0x1A, 0x1A)
TABLE_R  = RGBColor(0xF7, 0xF7, 0xF7)
GREY     = RGBColor(0x66, 0x66, 0x66)
GREY_MID = RGBColor(0x88, 0x88, 0x88)

POPPINS = "Poppins"
KAISEI  = "Kaisei Decol"

FS_COVER    = 60
FS_SECTION  = 48
FS_CALLOUT  = 36
FS_HEADLINE = 28
FS_SUBLINE  = 28
FS_EYEBROW  =  8
FS_BODY     = 10
FS_CARD_H   = 12
FS_CARD_B   = 10
FS_FOOTER   =  5
FS_STAT     = 44

# Letter-spacing (em units) applied to ALL CAPS elements.
# See design.md §5 Tracking, leading, alignment defaults.
LS_EYEBROW = 0.16   # 8pt × 0.16 = 1.28pt character spacing
LS_FOOTER  = 0.14   # 5pt × 0.14 = 0.70pt character spacing

# ─── Grid (all values in cm) ───────────────────────────────────────────
#
# Two heading-pair heights because column width determines wrap risk:
#   head_h      → narrow column (≤12 cm): left panel of split/table layouts.
#                 28 pt Kaisei in 10.5 cm wraps to 2 lines → needs ~2.4 cm for
#                 headline + 1.2 cm for subline + 0.2 cm gap = 3.8 cm total.
#   head_h_wide → full-width (23.8 cm): 28 pt rarely wraps at this width.
#                 1 line headline + 1 line subline + gap = 2.6 cm is enough.
#
# content_y / card_y: first row of content BELOW the heading pair + 0.3 cm gap.
# Both heading frames START at head_y = 1.25 cm.
#
G = {
    "eyebrow_y":   0.55,  "eyebrow_h":  0.45,
    "head_y":      1.25,
    "head_h":      3.80,  # narrow column heading pair (split / table left panel)
    "head_h_wide": 2.60,  # full-width heading pair (cards, 2×2, list)
    "content_y":   5.30,  # body/blocks below narrow heading  (1.25 + 3.80 + 0.25)
    "content_h":   7.95,  # to footer – 0.20: 13.45 – 0.20 – 5.30
    "card_y":      4.10,  # cards below wide heading          (1.25 + 2.60 + 0.25)
    "card_h":      9.15,  # to footer – 0.20: 13.45 – 0.20 – 4.10
    "footer_y":   13.45,  "footer_h":  0.60,
    "ml":          0.80,  # left margin
    "mr":         24.60,  # right edge (25.4 – 0.8)
    "cw":         23.80,  # full content width
    "left_w":     10.50,  # split-layout left panel width
    "right_x":    11.80,  # split-layout right panel left edge
    "right_w":    12.80,  # split-layout right panel width
}

# Names that mean "no external client" — footer shows agency name alone
_INTERNAL = {"THE THOUGHTFUL AGENCY", "TTA", "CLIENT", "", "INTERNAL", "N/A"}

SCRIPT_DIR = Path(__file__).parent
ASSETS     = SCRIPT_DIR / "assets"
LOGO_BLK   = str(ASSETS / "logo-black.png")
LOGO_WHT   = str(ASSETS / "logo-white.png")


# ═══════════════════════════════════════════════════════════════════════
# LOW-LEVEL HELPERS
# ═══════════════════════════════════════════════════════════════════════

def _blank(prs: Presentation):
    layout = None
    for l in prs.slide_layouts:
        if l.name == "Blank":
            layout = l
            break
    if layout is None:
        layout = prs.slide_layouts[6]
    return prs.slides.add_slide(layout)


def _bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _no_shadow(shape):
    """
    Strip the default drop shadow from a shape. PowerPoint applies a preset
    shape-style shadow by default whenever a shape is added via the API;
    appending an explicit empty <a:effectLst/> to the shape's spPr overrides
    the inherited effect, ensuring zero shadow.
    Per design.md §9: drop shadows are never used, anywhere, with no exceptions.
    """
    sp = shape._element
    spPr = sp.find(qn("p:spPr"))
    if spPr is None:
        return
    for el in spPr.findall(qn("a:effectLst")):
        spPr.remove(el)
    etree.SubElement(spPr, qn("a:effectLst"))


def _rect(slide, l, t, w, h, fill_color: RGBColor,
          line_color: Optional[RGBColor] = None):
    shape = slide.shapes.add_shape(1, Cm(l), Cm(t), Cm(w), Cm(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
    _no_shadow(shape)   # design.md §9 — no drop shadow, anywhere, ever
    return shape


def _scrim(slide, l, t, w, h, color: RGBColor, alpha_pct: int):
    """
    Translucent rectangle used as a legibility scrim over background imagery
    on cover/section slides. alpha_pct is 0–100 (percent opacity of the fill).
    """
    shape = _rect(slide, l, t, w, h, color)
    sp = shape._element
    spPr = sp.find(qn("p:spPr"))
    if spPr is None:
        return shape
    for el in spPr.findall(qn("a:solidFill")):
        spPr.remove(el)
    solid = etree.SubElement(spPr, qn("a:solidFill"))
    srgb = etree.SubElement(solid, qn("a:srgbClr"))
    srgb.set("val", f"{color[0]:02X}{color[1]:02X}{color[2]:02X}")
    alpha = etree.SubElement(srgb, qn("a:alpha"))
    alpha.set("val", str(max(0, min(100, alpha_pct)) * 1000))
    return shape


def _box(slide, l, t, w, h):
    """Text box with zero internal margins."""
    tb = slide.shapes.add_textbox(Cm(l), Cm(t), Cm(w), Cm(h))
    tf = tb.text_frame
    tf.word_wrap   = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Cm(0)
    return tf


def _para(tf, align=PP_ALIGN.LEFT, sp_before=0, sp_after=0, first=False,
          line_spacing: Optional[float] = None):
    """
    line_spacing: multiplier (1.0 = single, 1.5 = 1.5-line). None = default.
    Per design.md §5: all headings use single line spacing (1.0) and zero
    paragraph spacing (sp_before=0, sp_after=0).
    """
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment    = align
    p.space_before = Pt(sp_before)
    p.space_after  = Pt(sp_after)
    if line_spacing is not None:
        p.line_spacing = line_spacing
    return p


def _run(para, text, font=POPPINS, size=11, bold=False, italic=False,
         color: Optional[RGBColor] = None, letter_spacing_em: Optional[float] = None):
    run = para.add_run()
    run.text        = text
    run.font.name   = font
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    if letter_spacing_em is not None:
        _set_spacing(run, letter_spacing_em, size)
    return run


def _set_spacing(run, em_value: float, size_pt: float):
    """
    Apply character spacing (PPT 'spc' attribute) on a run, expressed in em units
    relative to the font size. Per design.md §5: eyebrow 0.16em, footer 0.14em.
    The spc attribute is in 1/100 pt; spc = em × pt × 100.
    Falls through silently if the underlying XML API differs.
    """
    try:
        spc_value = int(round(em_value * size_pt * 100))
        rPr = run._r.get_or_add_rPr()
        rPr.set("spc", str(spc_value))
    except Exception:
        pass


def _logo(slide, dark_bg=False):
    path = LOGO_WHT if dark_bg else LOGO_BLK
    if Path(path).exists():
        slide.shapes.add_picture(path, Cm(0.5), Cm(0.4), width=Cm(1.6))


# ═══════════════════════════════════════════════════════════════════════
# SHARED LAYOUT COMPONENTS
# ═══════════════════════════════════════════════════════════════════════

def _footer(slide, client: str, year: str, deck_label: str, dark=True):
    """Three-part footer. Avoids 'AGENCY × AGENCY' when no real client."""
    y     = G["footer_y"]
    h     = G["footer_h"]
    color = WHITE if dark else GREY

    if client.upper() in _INTERNAL:
        left_text = "THE THOUGHTFUL AGENCY"
    else:
        left_text = f"{client.upper()} × THE THOUGHTFUL AGENCY"

    tf = _box(slide, G["ml"], y, 10.0, h)
    p  = _para(tf, PP_ALIGN.LEFT, first=True)
    _run(p, left_text, size=FS_FOOTER, color=color, letter_spacing_em=LS_FOOTER)

    tf = _box(slide, 10.5, y, 4.4, h)
    p  = _para(tf, PP_ALIGN.CENTER, first=True)
    _run(p, str(year), size=FS_FOOTER, color=color, letter_spacing_em=LS_FOOTER)

    tf = _box(slide, 15.2, y, G["mr"] - 15.2, h)
    p  = _para(tf, PP_ALIGN.RIGHT, first=True)
    _run(p, deck_label.upper(), size=FS_FOOTER, color=color, letter_spacing_em=LS_FOOTER)


def _eyebrow(slide, bold_part: str, regular_part: str, dark=False,
             x=None, w=None):
    """Small-caps eyebrow: BLUE BOLD part + black/white regular part."""
    if not bold_part and not regular_part:
        return
    x = x if x is not None else G["ml"]
    w = w if w is not None else G["cw"]
    text_color = WHITE if dark else BLACK
    tf = _box(slide, x, G["eyebrow_y"], w, G["eyebrow_h"])
    p  = _para(tf, PP_ALIGN.LEFT, first=True)
    if bold_part:
        _run(p, bold_part.upper() + (" " if regular_part else ""),
             size=FS_EYEBROW, bold=True, color=BLUE,
             letter_spacing_em=LS_EYEBROW)
    if regular_part:
        _run(p, regular_part.upper(), size=FS_EYEBROW, color=text_color,
             letter_spacing_em=LS_EYEBROW)


def _heading_pair(slide, headline: str, subline: str, x: float, w: float,
                  color=BLACK, wide=False):
    """
    ONE text frame containing both heading lines — text flows naturally so
    a wrapped line 1 pushes line 2 down rather than overflowing into a
    separate box at a fixed Y coordinate.

    Per design.md §5 headline-pair rule (Poppins Bold first, Kaisei second,
    blue full stop closes line 2 in Poppins Bold weight):
      • headline  → line 1: Poppins Bold (punchy, direct, NO closing dot)
      • subline   → line 2: Kaisei Decol Regular + blue full stop in Poppins Bold

    wide=False  → narrow column (left panel of split/table): head_h = 3.80 cm
    wide=True   → full-width heading (cards, 2×2, list):    head_h = 2.60 cm
    """
    h  = G["head_h_wide"] if wide else G["head_h"]
    tf = _box(slide, x, G["head_y"], w, h)

    if headline:
        p = _para(tf, first=True, line_spacing=1.0)
        _run(p, headline, font=POPPINS, size=FS_HEADLINE, bold=True, color=color)

    if subline:
        p = _para(tf, line_spacing=1.0)
        _run(p, subline, font=KAISEI, size=FS_SUBLINE, color=color)
        # Brand mark — blue full stop, Poppins Bold, even on the Kaisei line.
        _run(p, ".", font=POPPINS, size=FS_SUBLINE, bold=True, color=BLUE)


# ═══════════════════════════════════════════════════════════════════════
# SLIDE BUILDERS
# ═══════════════════════════════════════════════════════════════════════

def build_cover(prs, s, client, year, deck_label):
    """
    Dark cover: logo TL · year TR · large Poppins Bold title BL · client below.

    Optional `image_path`: if supplied and resolvable, the image is inserted
    full-bleed behind the title and a dark scrim (#141414 at ~62% opacity) is
    drawn over it so the white type stays legible. Logo, year, and title
    render unchanged on top. Used by Mode C to carry across hero imagery
    from a source deck's cover slide.
    """
    slide = _blank(prs)
    _bg(slide, DARK)
    image_path = s.get("image_path")
    if image_path:
        _image_panel(slide, 0, 0, SLIDE_W.cm, SLIDE_H.cm, image_path, label="COVER")
        _scrim(slide, 0, 0, SLIDE_W.cm, SLIDE_H.cm, DARK, 62)
    _logo(slide, dark_bg=True)

    tf = _box(slide, 20.5, 0.35, 4.0, 0.70)
    p  = _para(tf, PP_ALIGN.RIGHT, first=True)
    _run(p, str(year), font=KAISEI, size=10, color=WHITE)

    title = s.get("title", s.get("headline", deck_label))
    tf    = _box(slide, G["ml"], 7.20, 19.5, 5.80)
    p     = _para(tf, first=True, line_spacing=0.8)
    _run(p, title.upper(), font=POPPINS, size=FS_COVER, bold=True, color=WHITE)

    subtitle = s.get("subtitle", "")
    if not subtitle and client and client.upper() not in _INTERNAL:
        subtitle = client
    if subtitle:
        p2 = _para(tf, sp_before=8)
        _run(p2, subtitle, font=KAISEI, size=12, color=WHITE)


def build_section(prs, s, client, year, deck_label):
    """
    Off-white section divider: logo TL · large Poppins Bold title in lower third.

    Optional `image_path`: if supplied and resolvable, the image is inserted
    full-bleed behind the title and a light scrim (#F5F5F3 at ~74% opacity) is
    drawn over it so the black type stays legible. Logo and title render
    unchanged on top. Used by Mode C to carry across imagery from a source
    deck's section divider slides.
    """
    slide = _blank(prs)
    _bg(slide, OFFWHITE)
    image_path = s.get("image_path")
    if image_path:
        _image_panel(slide, 0, 0, SLIDE_W.cm, SLIDE_H.cm, image_path, label="SECTION")
        _scrim(slide, 0, 0, SLIDE_W.cm, SLIDE_H.cm, OFFWHITE, 74)
    _logo(slide, dark_bg=False)

    title = s.get("title", s.get("headline", "SECTION"))
    tf    = _box(slide, G["ml"], 8.60, 20.5, 4.50)
    p     = _para(tf, first=True, line_spacing=1.0)
    _run(p, title.upper(), font=POPPINS, size=FS_SECTION, bold=True, color=BLACK)

    body = s.get("body", s.get("subtitle", ""))
    if body:
        p2 = _para(tf, sp_before=10)
        _run(p2, body, font=POPPINS, size=FS_BODY, color=BLACK)


def build_callout_dark(prs, s, client, year, deck_label):
    """
    Dark bg: eyebrow · Poppins Bold headline (line 1) + Kaisei subline (line 2) +
    blue full stop · footer. Per design.md §5 — line 1 Poppins Bold (no dot),
    line 2 Kaisei + Poppins-Bold blue dot.
    """
    slide = _blank(prs)
    _bg(slide, DARK)
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=True)

    headline = s.get("headline", "")
    subline  = s.get("subline", "")

    # One combined frame. 36 pt in 23.8 cm: each line ~1.27 cm.
    tf = _box(slide, G["ml"], 2.80, G["cw"], 8.00)

    if headline:
        p = _para(tf, first=True, line_spacing=1.0)
        _run(p, headline, font=POPPINS, size=FS_CALLOUT, bold=True, color=WHITE)
    if subline:
        p = _para(tf, line_spacing=1.0)
        _run(p, subline, font=KAISEI, size=FS_CALLOUT, color=WHITE)
        # Brand mark — Poppins Bold blue full stop on the Kaisei line.
        _run(p, ".", font=POPPINS, size=FS_CALLOUT, bold=True, color=BLUE)

    _footer(slide, client, year, deck_label, dark=True)


def build_callout_light(prs, s, client, year, deck_label):
    """
    Off-white bg: eyebrow · Poppins Bold headline (line 1) + Kaisei subline (line 2) +
    blue full stop · no footer. Same line order as callout_dark.
    """
    slide = _blank(prs)
    _bg(slide, OFFWHITE)
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)

    headline = s.get("headline", "")
    subline  = s.get("subline", "")
    body     = s.get("body", "")

    tf = _box(slide, G["ml"], 2.80, G["cw"], 8.00)

    if headline:
        p = _para(tf, first=True, line_spacing=1.0)
        _run(p, headline, font=POPPINS, size=FS_CALLOUT, bold=True, color=BLACK)
    if subline:
        p = _para(tf, line_spacing=1.0)
        _run(p, subline, font=KAISEI, size=FS_CALLOUT, color=BLACK)
        _run(p, ".", font=POPPINS, size=FS_CALLOUT, bold=True, color=BLUE)
    if body:
        p3 = _para(tf, sp_before=18)
        _run(p3, body, font=POPPINS, size=FS_BODY, color=BLACK)


def build_content_split(prs, s, client, year, deck_label):
    """
    White bg: left panel (eyebrow · heading pair · body) · right panel (blocks or bullets).
    Heading pair uses the NARROW height (3.80 cm) — accommodates a 2-line 28 pt headline.
    Body starts at content_y (5.30 cm) which is safely below the heading frame.
    Footer.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    ml = G["ml"];  lw = G["left_w"]
    rx = G["right_x"];  rw = G["right_w"]

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=ml, w=lw)

    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=ml, w=lw, wide=False)

    body = s.get("body", "")
    if body:
        tf = _box(slide, ml, G["content_y"], lw, G["content_h"])
        p  = _para(tf, first=True)
        _run(p, body, size=FS_BODY, color=BLACK)

    # Right panel — equal-height blocks from head_y to footer
    avail_h = G["footer_y"] - 0.20 - G["head_y"]   # ~11.90 cm
    blocks  = s.get("right_blocks", [])

    if blocks:
        n      = min(len(blocks), 3)
        gap    = 0.25
        slot_h = (avail_h - gap * (n - 1)) / n

        for i, blk in enumerate(blocks[:n]):
            by  = G["head_y"] + i * (slot_h + gap)
            tf  = _box(slide, rx, by, rw, slot_h)

            if blk.get("heading"):
                p = _para(tf, first=True, line_spacing=1.0)
                _run(p, blk["heading"], size=14, bold=True, color=BLACK)

            label = blk.get("label", "")
            btext = blk.get("body", "")
            if label or btext:
                p2 = _para(tf, sp_before=2)
                if label:
                    _run(p2, label.upper() + ": ",
                         size=FS_EYEBROW, bold=True, color=BLUE)
                if btext:
                    _run(p2, btext, size=FS_CARD_B, color=BLACK)

    elif s.get("bullets"):
        tf = _box(slide, rx, G["head_y"], rw, avail_h)
        for i, bullet in enumerate(s["bullets"]):
            p = _para(tf, first=(i == 0), sp_after=5)
            _run(p, "•  " + bullet, size=FS_BODY, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_content_cards(prs, s, client, year, deck_label, n_cols=3):
    """
    White bg: eyebrow · WIDE heading pair · n numbered card columns.
    Cards start at card_y (4.10 cm) — below the 2.60 cm wide heading frame.
    Footer.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=G["cw"], wide=True)

    columns = s.get("columns", [])[:n_cols]
    if not columns:
        _footer(slide, client, year, deck_label, dark=False)
        return

    card_y = G["card_y"];  card_h = G["card_h"]

    if n_cols == 3:
        col_w, gap, start_x = 7.55, 0.375, G["ml"]
    else:
        col_w, gap, start_x = 5.55, 0.350, G["ml"]

    for i, col in enumerate(columns):
        x = start_x + i * (col_w + gap)
        _rect(slide, x, card_y, col_w, card_h, CARD)

        pad = 0.30
        tf  = _box(slide, x + pad, card_y + pad, col_w - pad * 2, card_h - pad * 2)

        p = _para(tf, first=True, sp_after=8)
        _run(p, f"0{i + 1}", size=FS_EYEBROW, color=GREY_MID)

        p2 = _para(tf, line_spacing=1.0)
        _run(p2, col.get("heading", ""), font=KAISEI, size=18, color=BLACK)

        label = col.get("label", "")
        btext = col.get("body", "")
        if label or btext:
            p3 = _para(tf)
            if label:
                _run(p3, label.upper() + ": ", size=FS_EYEBROW, bold=True, color=BLUE)
            if btext:
                _run(p3, btext, size=FS_CARD_B, color=BLACK)

        for bullet in col.get("bullets", []):
            pb = _para(tf, sp_before=2)
            _run(pb, "•  " + bullet, size=FS_CARD_B, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_content_2x2(prs, s, client, year, deck_label):
    """White bg: eyebrow · WIDE heading pair · 2×2 grid of content boxes. Footer."""
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=G["cw"], wide=True)

    items = s.get("boxes", s.get("columns", []))[:4]

    cy   = G["card_y"]
    gap  = 0.22
    bw   = (G["cw"] - gap) / 2
    bh   = (G["card_h"] - gap) / 2

    positions = [
        (G["ml"],           cy),
        (G["ml"] + bw + gap, cy),
        (G["ml"],           cy + bh + gap),
        (G["ml"] + bw + gap, cy + bh + gap),
    ]

    for i, item in enumerate(items):
        lx, ty = positions[i]
        _rect(slide, lx, ty, bw, bh, CARD)
        pad = 0.30
        tf  = _box(slide, lx + pad, ty + pad, bw - pad * 2, bh - pad * 2)

        p = _para(tf, first=True, line_spacing=1.0)
        _run(p, item.get("heading", ""), size=FS_CARD_H, bold=True, color=BLACK)

        p2 = _para(tf)
        _run(p2, item.get("body", ""), size=FS_CARD_B, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_content_list(prs, s, client, year, deck_label):
    """White bg: eyebrow · WIDE heading pair · 4 columns with headings + bullets. Footer."""
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=G["cw"], wide=True)

    columns = s.get("columns", [])[:4]
    if not columns:
        _footer(slide, client, year, deck_label, dark=False)
        return

    n_cols = len(columns)
    gap    = 0.35
    col_w  = (G["cw"] - gap * (n_cols - 1)) / n_cols

    for i, col in enumerate(columns):
        x  = G["ml"] + i * (col_w + gap)
        tf = _box(slide, x, G["card_y"], col_w, G["card_h"])

        p = _para(tf, first=True, line_spacing=1.0)
        _run(p, col.get("heading", ""), font=KAISEI, size=22, color=BLACK)

        if col.get("subheading"):
            p2 = _para(tf, line_spacing=1.0)
            _run(p2, col["subheading"], font=KAISEI, size=22, color=BLUE)

        if col.get("label"):
            p3 = _para(tf, line_spacing=1.0)
            _run(p3, col["label"], size=FS_CARD_H, bold=True, color=BLACK)

        for bullet in col.get("bullets", col.get("body_lines", [])):
            pb = _para(tf, sp_after=2)
            _run(pb, "•  " + bullet, size=FS_CARD_B, color=BLACK)

        if col.get("body"):
            pb = _para(tf, sp_before=4)
            _run(pb, col["body"], size=FS_CARD_B, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_stats(prs, s, client, year, deck_label):
    """Dark bg: eyebrow · oversized stat (Poppins Bold) + context (Kaisei) · footer."""
    slide = _blank(prs)
    _bg(slide, DARK)
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=True)

    stat    = s.get("stat", "")
    context = s.get("context", s.get("subline", ""))

    # Stat + context live in ONE text box (design.md §5 single-text-box rule).
    # The Poppins-Bold stat is line 1, the Kaisei context is line 2 — same
    # heading-pair construction as elsewhere.
    if stat or context:
        tf = _box(slide, G["ml"], 3.00, G["cw"], 5.40)
        if stat:
            p = _para(tf, first=True, line_spacing=1.0)
            _run(p, stat, font=POPPINS, size=FS_STAT, bold=True, color=WHITE)
        if context:
            p = _para(tf, line_spacing=1.0)
            _run(p, context, font=KAISEI, size=FS_STAT, color=WHITE)

    _footer(slide, client, year, deck_label, dark=True)


def build_table(prs, s, client, year, deck_label):
    """
    White bg: left panel (eyebrow · NARROW heading pair · body) · right panel (table).
    Table aligns to head_y so it sits level with the heading on the left.
    Footer.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    ml = G["ml"];  lw = G["left_w"]
    rx = G["right_x"]

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=ml, w=lw)

    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=ml, w=lw, wide=False)

    body = s.get("body", "")
    if body:
        tf = _box(slide, ml, G["content_y"], lw, G["content_h"])
        p  = _para(tf, first=True)
        _run(p, body, size=FS_BODY, color=BLACK)

    tdata   = s.get("table", {})
    headers = tdata.get("headers", [])
    rows    = tdata.get("rows", [])

    if headers and rows:
        n_rows = len(rows) + 1
        n_cols = len(headers)
        # Row height: distribute evenly in the available right-panel height
        avail  = G["footer_y"] - 0.20 - G["head_y"]
        row_h  = min(avail / n_rows, 1.00)
        tbl_h  = n_rows * row_h

        tbl_shape = slide.shapes.add_table(
            n_rows, n_cols,
            Cm(rx), Cm(G["head_y"]),
            Cm(G["mr"] - rx), Cm(tbl_h)
        )
        _no_shadow(tbl_shape)   # design.md §9
        tbl = tbl_shape.table

        for ci, hdr in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_H
            cell.margin_left         = Cm(0.20)
            p    = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run  = p.runs[0] if p.runs else p.add_run()
            run.text            = hdr.upper()
            run.font.name       = POPPINS
            run.font.size       = Pt(9)
            run.font.bold       = True
            run.font.color.rgb  = WHITE

        for ri, row in enumerate(rows):
            fill_c = TABLE_R if ri % 2 == 0 else WHITE
            for ci, val in enumerate(row[:n_cols]):
                cell = tbl.cell(ri + 1, ci)
                cell.fill.solid()
                cell.fill.fore_color.rgb = fill_c
                cell.margin_left         = Cm(0.20)
                p    = cell.text_frame.paragraphs[0]
                run  = p.runs[0] if p.runs else p.add_run()
                run.text            = str(val)
                run.font.name       = POPPINS
                run.font.size       = Pt(FS_CARD_B)
                run.font.color.rgb  = BLACK

    _footer(slide, client, year, deck_label, dark=False)


def build_closing(prs, s, client, year, deck_label):
    """
    Dark bg: centred Kaisei intro · Poppins Bold items (one box each) · tagline.
    No footer. Items are SHORT (1–4 words) so each fits on one 32 pt line.
    Box height of 1.80 cm is calibrated for 1 line at 32 pt — safe for short items.
    """
    slide = _blank(prs)
    _bg(slide, DARK)

    intro   = s.get("intro",   s.get("headline", "Next Steps"))
    items   = s.get("items",   s.get("bullets",  []))[:4]
    tagline = s.get("tagline", s.get("body",      "LET'S MAKE IT THOUGHTFUL"))

    item_h  = 1.80   # 32 pt ≈ 1.13 cm per line; 1.80 gives comfortable single-line room
    gap     = 0.20
    intro_h = 1.40
    tag_h   = 0.50
    tag_gap = 0.50

    block_h = intro_h + gap + len(items) * (item_h + gap) + tag_gap + tag_h
    start_y = max(1.20, (SLIDE_H.cm - block_h) / 2)

    # Intro — Kaisei Decol
    tf = _box(slide, 2.0, start_y, 21.4, intro_h)
    p  = _para(tf, PP_ALIGN.CENTER, first=True, line_spacing=1.0)
    _run(p, intro, font=KAISEI, size=32, color=WHITE)

    # Action items — one text box each, precise positioning
    for j, item in enumerate(items):
        text = item if item.endswith(".") else item + "."
        iy   = start_y + intro_h + gap + j * (item_h + gap)
        tf   = _box(slide, 2.0, iy, 21.4, item_h)
        p    = _para(tf, PP_ALIGN.CENTER, first=True, line_spacing=1.0)
        _run(p, text, font=POPPINS, size=32, bold=True, color=WHITE)

    # Tagline — small, last word bolded
    if tagline and items:
        ty    = start_y + intro_h + gap + len(items) * (item_h + gap) + tag_gap
        tf    = _box(slide, 2.0, ty, 21.4, tag_h)
        p     = _para(tf, PP_ALIGN.CENTER, first=True)
        words = tagline.upper().split()
        for wi, word in enumerate(words):
            is_last = wi == len(words) - 1
            _run(p, word + ("" if is_last else " "),
                 size=10, bold=is_last, color=WHITE)


# ═══════════════════════════════════════════════════════════════════════
# IMAGE / CONTENT PANEL HELPER
# ───────────────────────────────────────────────────────────────────────
# Used by image_right_third, image_left_third, content_right_half,
# content_left_half and full_page_data. If image_path is supplied and
# resolvable, the image is inserted and scaled to fill the panel. Otherwise
# a soft grey placeholder rectangle is drawn so the slide is still usable
# as a layout-only template the user can drop assets into manually.
# ═══════════════════════════════════════════════════════════════════════

PLACEHOLDER = RGBColor(0xF3, 0xF3, 0xF3)


def _image_panel(slide, x, y, w, h, image_path: Optional[str], label: str = "IMAGE"):
    """
    Draw a full-bleed panel at (x, y, w, h) in cm. If image_path is provided
    and exists, insert the image cropped/scaled to fill the panel. Otherwise
    draw a grey placeholder rectangle with a small centred label.
    """
    if image_path:
        # Resolve path: absolute, or relative to script dir, or relative to project root
        candidates = [Path(image_path)]
        if not Path(image_path).is_absolute():
            candidates.append(SCRIPT_DIR / image_path)
            candidates.append(SCRIPT_DIR.parent / image_path)
        for cand in candidates:
            if cand.exists():
                slide.shapes.add_picture(str(cand), Cm(x), Cm(y), Cm(w), Cm(h))
                return

    # Fallback — placeholder rectangle with centred label
    _rect(slide, x, y, w, h, PLACEHOLDER)
    tf = _box(slide, x, y + h / 2 - 0.3, w, 0.6)
    p  = _para(tf, PP_ALIGN.CENTER, first=True)
    _run(p, label.upper() + " PLACEHOLDER", size=FS_EYEBROW, bold=True,
         color=GREY_MID, letter_spacing_em=LS_EYEBROW)


# ═══════════════════════════════════════════════════════════════════════
# NEW SLIDE BUILDERS (added May 2026)
# ═══════════════════════════════════════════════════════════════════════

def build_image_right_third(prs, s, client, year, deck_label):
    """
    White bg: text on left two-thirds (eyebrow · heading · body) ·
    full-bleed image on right third (8.91 × 14.29 cm, edge to edge). Footer.
    Use for: feature spotlights, hero stories with one strong supporting image.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    # Image panel: right third, full bleed
    panel_x, panel_w = 16.51, 8.91
    _image_panel(slide, panel_x, 0, panel_w, SLIDE_H.cm,
                 s.get("image_path"), label="IMAGE")

    # Text column: 0.8 → 15.54 (14.74 cm wide)
    text_w = panel_x - G["ml"] - 0.17
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=G["ml"], w=text_w)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=text_w, wide=False)

    body = s.get("body", "")
    if body:
        tf = _box(slide, G["ml"], G["content_y"], text_w, G["content_h"])
        p  = _para(tf, first=True)
        _run(p, body, size=FS_BODY, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_image_left_third(prs, s, client, year, deck_label):
    """
    Mirror of image_right_third. Image fills left third (0 → 8.91, full bleed) ·
    text on right two-thirds. Eyebrow stays top-left of the text column.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    panel_w = 8.91
    _image_panel(slide, 0, 0, panel_w, SLIDE_H.cm,
                 s.get("image_path"), label="IMAGE")

    text_x = panel_w + 0.95             # 9.86
    text_w = G["mr"] - text_x            # 24.6 − 9.86 = 14.74

    # Eyebrow sits in the standard top-left position (x = 0.8, over the image
    # panel) — matches every other slide. Same black-text styling.
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=G["ml"], w=panel_w - G["ml"])
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=text_x, w=text_w, wide=False)

    body = s.get("body", "")
    if body:
        tf = _box(slide, text_x, G["content_y"], text_w, G["content_h"])
        p  = _para(tf, first=True)
        _run(p, body, size=FS_BODY, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_content_right_half(prs, s, client, year, deck_label):
    """
    White bg: text on left half (~11 cm) · full-bleed content panel on right
    half (12.7 → 25.4, full height). The right panel takes an optional
    image_path; otherwise a placeholder is drawn — useful when slotting in
    charts, screenshots, or hero imagery after generation. Footer.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    panel_x, panel_w = 12.7, 12.72
    _image_panel(slide, panel_x, 0, panel_w, SLIDE_H.cm,
                 s.get("image_path"), label="CONTENT")

    text_w = panel_x - G["ml"] - 0.96    # 10.94 cm — matches reference
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=G["ml"], w=text_w)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=text_w, wide=False)

    body = s.get("body", "")
    if body:
        tf = _box(slide, G["ml"], G["content_y"], text_w, G["content_h"])
        p  = _para(tf, first=True)
        _run(p, body, size=FS_BODY, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_content_left_half(prs, s, client, year, deck_label):
    """
    Mirror of content_right_half. Content panel fills left half (0 → 12.7,
    full height) · text on right half. Eyebrow sits top-left of the text column.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    panel_w = 12.7
    _image_panel(slide, 0, 0, panel_w, SLIDE_H.cm,
                 s.get("image_path"), label="CONTENT")

    text_x = panel_w + 0.96              # 13.66
    text_w = G["mr"] - text_x            # 10.94

    # Eyebrow sits in the standard top-left position (x = 0.8, over the content
    # panel) — matches every other slide.
    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=G["ml"], w=panel_w - G["ml"])
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=text_x, w=text_w, wide=False)

    body = s.get("body", "")
    if body:
        tf = _box(slide, text_x, G["content_y"], text_w, G["content_h"])
        p  = _para(tf, first=True)
        _run(p, body, size=FS_BODY, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_full_page_data(prs, s, client, year, deck_label):
    """
    White bg: eyebrow + heading pair sit in the top band; one large content
    panel below (23.8 × 10.21 cm) for a full-bleed chart, dashboard image,
    diagram, or large data visualisation. Footer.

    Optional image_path inserts the image into the panel; otherwise a
    placeholder is drawn. If a `table` field is supplied (same shape as the
    `table` slide type), a data table is rendered inside the panel instead.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)

    # full_page_data uses a SINGLE-LINE heading only — Poppins Bold 28pt.
    # No Kaisei subline or blue full stop here: the data panel below carries
    # the rest of the meaning. Subline is intentionally ignored even if
    # supplied in the spec.
    head_w = G["cw"]
    tf = _box(slide, G["ml"], G["head_y"], head_w, 1.40)
    if s.get("headline"):
        p = _para(tf, first=True, line_spacing=1.0)
        _run(p, s["headline"], font=POPPINS, size=FS_HEADLINE, bold=True, color=BLACK)

    panel_x, panel_y = G["ml"], 2.81
    panel_w, panel_h = G["cw"], 10.21

    tdata = s.get("table")
    if tdata and tdata.get("headers") and tdata.get("rows"):
        # Render a full-page table inside the panel area
        headers = tdata["headers"]
        rows    = tdata["rows"]
        n_rows  = len(rows) + 1
        n_cols  = len(headers)
        row_h   = min(panel_h / n_rows, 1.00)
        tbl_h   = n_rows * row_h

        col_widths = s.get("col_widths")
        header_rows = set(s.get("header_rows", []) or [])
        highlight_filled = bool(s.get("highlight_filled", False))

        tbl_shape = slide.shapes.add_table(
            n_rows, n_cols,
            Cm(panel_x), Cm(panel_y),
            Cm(panel_w), Cm(tbl_h)
        )
        _no_shadow(tbl_shape)
        tbl = tbl_shape.table

        if col_widths and len(col_widths) == n_cols:
            weights = [max(float(w), 0.1) for w in col_widths]
            total = sum(weights)
            for ci in range(n_cols):
                tbl.columns[ci].width = Cm(panel_w * weights[ci] / total)

        def _style_header_cell(cell, text):
            cell.fill.solid()
            cell.fill.fore_color.rgb = TABLE_H
            cell.margin_left = Cm(0.20)
            p = cell.text_frame.paragraphs[0]
            run = p.runs[0] if p.runs else p.add_run()
            run.text = str(text).upper()
            run.font.name = POPPINS
            run.font.size = Pt(9)
            run.font.bold = True
            run.font.color.rgb = WHITE

        for ci, hdr in enumerate(headers):
            _style_header_cell(tbl.cell(0, ci), hdr)

        for ri, row in enumerate(rows):
            if ri in header_rows:
                for ci in range(n_cols):
                    val = row[ci] if ci < len(row) else ""
                    _style_header_cell(tbl.cell(ri + 1, ci), val)
                continue
            fill_c = TABLE_R if ri % 2 == 0 else WHITE
            for ci, val in enumerate(row[:n_cols]):
                cell = tbl.cell(ri + 1, ci)
                if highlight_filled and str(val).strip():
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = BLUE
                    text_color = WHITE
                else:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = fill_c
                    text_color = BLACK
                cell.margin_left = Cm(0.20)
                p = cell.text_frame.paragraphs[0]
                run = p.runs[0] if p.runs else p.add_run()
                run.text = str(val)
                run.font.name = POPPINS
                run.font.size = Pt(FS_CARD_B)
                run.font.color.rgb = text_color
    else:
        _image_panel(slide, panel_x, panel_y, panel_w, panel_h,
                     s.get("image_path"), label="CONTENT")

    _footer(slide, client, year, deck_label, dark=False)


def build_timeline(prs, s, client, year, deck_label):
    """
    White bg: eyebrow + WIDE heading pair · optional Poppins-Regular
    subheading line · a horizontal blue marker line at y ≈ 5.28 with blue
    CIRCLE markers (ovals) above each card · 3–5 numbered cards below
    (01 · subheading · list copy).

    Card count is flexible (3–5). Card width and marker spacing recalculate
    to fill the row evenly. Use for: process steps, phased timelines,
    quarterly roadmaps.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=G["cw"], wide=True)

    subheading = s.get("subheading", "")
    if subheading:
        tf = _box(slide, G["ml"], 3.80, G["cw"], 0.50)
        p  = _para(tf, first=True, line_spacing=1.0)
        _run(p, subheading, font=POPPINS, size=FS_BODY, color=BLACK)

    items = s.get("items", s.get("columns", []))[:5]
    if len(items) < 3:
        # Pad to minimum of 3 — caller should send 3–5 but be lenient
        while len(items) < 3:
            items.append({"heading": "", "subheading": "", "body": ""})

    n        = len(items)
    line_y   = 5.28
    marker_y = 5.13
    marker_s = 0.34
    card_y   = 6.35
    card_h   = 5.31
    full_w   = G["cw"]                          # 23.80
    gap      = 0.27                              # gap between cards
    card_w   = (full_w - gap * (n - 1)) / n      # equal cards filling row

    # Horizontal timeline line — full content width, 1pt thick
    line_shape = slide.shapes.add_connector(1, Cm(G["ml"] + 0.13),
                                             Cm(line_y),
                                             Cm(G["ml"] + full_w - 0.13),
                                             Cm(line_y))
    line_shape.line.color.rgb = BLUE
    line_shape.line.width = Pt(1)
    _no_shadow(line_shape)

    for i, item in enumerate(items):
        cx = G["ml"] + i * (card_w + gap)

        # Blue circle marker centred over each card (shape type 9 = oval).
        # Using _rect's no-shadow + no-outline treatment via a small inline block.
        marker_x = cx + (card_w / 2) - (marker_s / 2)
        marker = slide.shapes.add_shape(9, Cm(marker_x), Cm(marker_y),
                                         Cm(marker_s), Cm(marker_s))
        marker.fill.solid()
        marker.fill.fore_color.rgb = BLUE
        marker.line.fill.background()
        _no_shadow(marker)

        # Card body
        _rect(slide, cx, card_y, card_w, card_h, PLACEHOLDER)

        pad = 0.20
        tf  = _box(slide, cx + pad, card_y + pad, card_w - pad * 2, card_h - pad * 2)

        # Number 01..05
        p = _para(tf, first=True, sp_after=4)
        _run(p, f"0{i + 1}", size=FS_EYEBROW, bold=True, color=BLUE,
             letter_spacing_em=LS_EYEBROW)

        # Subheading — Kaisei
        if item.get("heading") or item.get("subheading"):
            head = item.get("heading", item.get("subheading", ""))
            p2 = _para(tf, line_spacing=1.0, sp_after=4)
            _run(p2, head, font=KAISEI, size=14, color=BLACK)

        # Body / bullets
        if item.get("body"):
            p3 = _para(tf, sp_after=2)
            _run(p3, item["body"], size=FS_CARD_B, color=BLACK)
        for bullet in item.get("bullets", []):
            pb = _para(tf, sp_after=2)
            _run(pb, "•  " + bullet, size=FS_CARD_B, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_block_list(prs, s, client, year, deck_label):
    """
    White bg: eyebrow + WIDE heading pair · optional one-line subheading ·
    2–4 stacked grey blocks on the LEFT HALF (12.69 cm wide × ~1.97 cm tall)
    each holding a SUBHEADING + body line. Right half intentionally empty for
    breathing room (per reference slide). Footer.

    Use for: principles, value props, manifesto items, or any short
    horizontally-stacked list where each item needs a label + one-line body.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=G["cw"], wide=True)

    subheading = s.get("subheading", "")
    if subheading:
        tf = _box(slide, G["ml"], 3.80, G["left_w"], 0.50)
        p  = _para(tf, first=True, line_spacing=1.0)
        _run(p, subheading, font=POPPINS, size=FS_BODY, color=BLACK)

    blocks = s.get("blocks", s.get("items", []))[:4]
    if not blocks:
        _footer(slide, client, year, deck_label, dark=False)
        return

    bx, bw = 0.93, 12.69
    by_start = 5.17
    block_h  = 1.97
    block_gap = 0.25

    for i, blk in enumerate(blocks):
        by = by_start + i * (block_h + block_gap)
        _rect(slide, bx, by, bw, block_h, PLACEHOLDER)

        pad = 0.21
        tf  = _box(slide, bx + pad, by + pad, bw - pad * 2, block_h - pad * 2)

        # Subheading — bold all-caps, small
        sub = blk.get("subheading", blk.get("heading", ""))
        if sub:
            p = _para(tf, first=True, line_spacing=1.0, sp_after=4)
            _run(p, sub.upper(), size=FS_EYEBROW, bold=True, color=BLUE,
                 letter_spacing_em=LS_EYEBROW)

        # Body / copy
        body = blk.get("body", blk.get("copy", ""))
        if body:
            p2 = _para(tf, line_spacing=1.1)
            _run(p2, body, size=FS_CARD_B, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_our_team(prs, s, client, year, deck_label):
    """
    White bg: eyebrow + WIDE heading pair · optional one-line subheading ·
    two side-by-side grey panels.

      Left panel ("CORE TEAM") — list of up to 5 team members. Each row:
        avatar circle (initials, Poppins Bold) + name (Poppins Bold) +
        title (Kaisei) + one-line description.

      Right panel — flexible. If `extended_team` is supplied as a list,
      renders a second member list. Otherwise renders a subheading + body
      copy block.

    Footer.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""), dark=False)
    _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                  x=G["ml"], w=G["cw"], wide=True)

    subheading = s.get("subheading", "")
    if subheading:
        tf = _box(slide, G["ml"], 3.80, G["cw"], 0.50)
        p  = _para(tf, first=True, line_spacing=1.0)
        _run(p, subheading, font=POPPINS, size=FS_BODY, color=BLACK)

    panel_y, panel_h = 4.59, 8.42
    panel_w = 11.65
    left_x  = 0.93
    right_x = 12.95

    # ── Uniform panel padding (top / left / right all equal) ──────────
    # Per design direction: top, left, and right padding all equal PAD.
    # Bottom padding is content-dependent — rows pack from the top with a
    # fixed row height; whatever space remains below the last row is fine.
    PAD       = 0.69
    LABEL_H   = 0.50
    LABEL_GAP = 0.30          # gap between blue panel label and first row
    content_top    = panel_y + PAD                       # 5.28
    rows_top       = content_top + LABEL_H + LABEL_GAP   # 6.08
    row_h          = 1.25                                # fixed per-member row
    AVATAR_W = 0.83
    AVATAR_H = 0.82
    AVATAR_PT = 7                                        # initials font size

    def _draw_panel(panel_x: float, members: list, label: str):
        """Render one team panel — grey rect + blue label + 1–5 member rows.

        Row height is fixed; rows pack from the top of the content area.
        Bottom padding is whatever space remains below the last row.
        """
        _rect(slide, panel_x, panel_y, panel_w, panel_h, PLACEHOLDER)

        # Blue panel label (CORE TEAM / EXTENDED TEAM) at PAD inset top-left.
        label_tf = _box(slide, panel_x + PAD, content_top,
                         panel_w - 2 * PAD, LABEL_H)
        lp = _para(label_tf, first=True)
        _run(lp, label.upper(), size=FS_EYEBROW, bold=True, color=BLUE,
             letter_spacing_em=LS_EYEBROW)

        avatar_x = panel_x + PAD
        # Avatar TOP-aligned with the name's top — they start on the same line.

        for i, m in enumerate(members[:5]):
            ry = rows_top + i * row_h
            name     = m.get("name", "")
            initials = "".join(w[0] for w in name.split()[:2]).upper() or "•"

            # Avatar top-aligned with name (both start at ry).
            oval = slide.shapes.add_shape(9,
                Cm(avatar_x), Cm(ry),
                Cm(AVATAR_W), Cm(AVATAR_H))
            oval.fill.solid()
            oval.fill.fore_color.rgb = BLUE
            oval.line.fill.background()
            _no_shadow(oval)
            otf = oval.text_frame
            otf.margin_left = otf.margin_right = otf.margin_top = otf.margin_bottom = Cm(0)
            op = otf.paragraphs[0]
            op.alignment = PP_ALIGN.CENTER
            orun = op.add_run()
            orun.text = initials
            orun.font.name = POPPINS
            orun.font.size = Pt(AVATAR_PT)
            orun.font.bold = True
            orun.font.color.rgb = WHITE

            # Name (Poppins Bold 8pt) · title (Poppins Regular 8pt) ·
            # description (Poppins Regular 8pt).
            text_x = avatar_x + AVATAR_W + 0.22         # tight gap after avatar
            text_w = panel_x + panel_w - PAD - text_x
            row_tf = _box(slide, text_x, ry, text_w, row_h)

            if name:
                p = _para(row_tf, first=True, line_spacing=1.0)
                _run(p, name, font=POPPINS, size=8, bold=True, color=BLACK)

            title = m.get("title", "")
            if title:
                p2 = _para(row_tf, line_spacing=1.0)
                _run(p2, title, font=POPPINS, size=8, color=BLACK)

            desc = m.get("description", m.get("body", ""))
            if desc:
                p3 = _para(row_tf, line_spacing=1.1, sp_before=1)
                _run(p3, desc, font=POPPINS, size=8, color=BLACK)

    # ── LEFT PANEL ────────────────────────────────────────────────────
    team        = s.get("team", s.get("members", []))[:5]
    left_label  = s.get("left_label",  "CORE TEAM")
    _draw_panel(left_x, team, left_label)

    # ── RIGHT PANEL ───────────────────────────────────────────────────
    extended = s.get("extended_team", [])
    if extended:
        right_label = s.get("right_label", "EXTENDED TEAM")
        _draw_panel(right_x, extended, right_label)
    else:
        # Subheading + body copy block — same uniform PAD on all four sides.
        _rect(slide, right_x, panel_y, panel_w, panel_h, PLACEHOLDER)
        right_sub  = s.get("right_subheading", "")
        right_body = s.get("right_body", "")
        tf = _box(slide,
                  right_x + PAD, content_top,
                  panel_w - 2 * PAD, panel_h - 2 * PAD)
        if right_sub:
            p = _para(tf, first=True, sp_after=6)
            _run(p, right_sub.upper(), size=FS_EYEBROW, bold=True, color=BLUE,
                 letter_spacing_em=LS_EYEBROW)
        if right_body:
            p = _para(tf, line_spacing=1.2)
            _run(p, right_body, font=POPPINS, size=8, color=BLACK)

    _footer(slide, client, year, deck_label, dark=False)


def build_freeform(prs, s, client, year, deck_label):
    """
    Brand-locked fallback used by Mode C (reformatting an existing .pptx) when
    a source slide's content shape does not match any of the 20 named templates.

    Frame (always rendered, even when interior is sparse):
      • White bg
      • Eyebrow (MANDATORY — supplied by the skill; inferred if source lacked one)
      • Optional Poppins Bold headline + Kaisei subline pair (narrow heading area)
      • Footer (MANDATORY)

    Interior — driven by `elements: [...]`:
      Each element is one of:
        { "kind": "text",  "text": "...", "heading": "(optional sub-heading)" }
        { "kind": "image", "image_path": "/abs/path" }
        { "kind": "table", "headers": [...], "rows": [[...]] }

    Layout rule (simple and predictable):
      - If at least one image element exists AND at least one text/table element
        exists → two-column split. Text/tables stack in the LEFT column
        (10.94 cm wide). Images stack in the RIGHT column (12.7 cm wide,
        full-bleed-to-edge — same panel x as content_right_half).
      - If only text/tables → full-width single column (23.8 cm).
      - If only images → grid the right-column geometry: 1 image = full panel,
        2 images = stacked halves, 3+ = 2-column grid that wraps.
    """
    slide = _blank(prs)
    _bg(slide, WHITE)

    elements = s.get("elements", []) or []
    columns_spec = s.get("columns")
    text_like = [e for e in elements if e.get("kind") in ("text", "table")]
    image_like = [e for e in elements if e.get("kind") == "image"]

    has_headline = bool(s.get("headline") or s.get("subline"))

    # ── Frame: eyebrow + (optional) heading pair + footer ─────────────
    eyebrow_w = G["cw"] if not image_like or not text_like else (12.7 - G["ml"] - 0.17)
    # Eyebrow sits over the text column when in split mode; full width otherwise.
    if image_like and text_like:
        text_x = G["ml"]
        text_w = 12.7 - G["ml"] - 0.96     # 10.94 — matches content_right_half
        img_x  = 12.7
        img_w  = 12.7
    elif image_like and not text_like:
        text_x = G["ml"]; text_w = G["cw"]
        img_x  = G["ml"]; img_w = G["cw"]
    else:
        text_x = G["ml"]; text_w = G["cw"]
        img_x  = G["ml"]; img_w = 0.0

    _eyebrow(slide, s.get("eyebrow_bold", ""), s.get("eyebrow_regular", ""),
             dark=False, x=G["ml"], w=text_w if (image_like and text_like) else G["cw"])

    if has_headline:
        _heading_pair(slide, s.get("headline", ""), s.get("subline", ""),
                      x=text_x, w=text_w, wide=(not (image_like and text_like)))

    # Vertical band available for elements
    content_top = G["content_y"] if has_headline else (G["eyebrow_y"] + G["eyebrow_h"] + 0.30)
    content_bot = G["footer_y"] - 0.20
    content_h   = content_bot - content_top

    # ── Interior layout ───────────────────────────────────────────────

    def _render_text(x, y, w, h, item):
        heading = item.get("heading", "")
        body    = item.get("text", "")
        tf = _box(slide, x, y, w, h)
        first = True
        if heading:
            p = _para(tf, first=True, line_spacing=1.1)
            _run(p, heading, font=POPPINS, size=FS_CARD_H, bold=True, color=BLACK)
            first = False
        if body:
            p = _para(tf, first=first, line_spacing=1.3, sp_before=2 if not first else 0)
            _run(p, body, font=POPPINS, size=FS_BODY, color=BLACK)

    def _render_table(x, y, w, h, item):
        headers = item.get("headers") or []
        rows    = item.get("rows") or []
        if not headers and not rows:
            return
        # Promote first row to header if no explicit headers.
        if not headers and rows:
            headers, rows = rows[0], rows[1:]
        n_rows = len(rows) + 1
        n_cols = max(len(headers), 1)
        row_h  = min(h / n_rows, 0.90)
        tbl_h  = n_rows * row_h
        tbl_shape = slide.shapes.add_table(n_rows, n_cols,
                                           Cm(x), Cm(y), Cm(w), Cm(tbl_h))
        _no_shadow(tbl_shape)
        tbl = tbl_shape.table
        for ci, hdr in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = TABLE_H
            cell.margin_left = Cm(0.20)
            p = cell.text_frame.paragraphs[0]
            run = p.runs[0] if p.runs else p.add_run()
            run.text = str(hdr).upper()
            run.font.name = POPPINS; run.font.size = Pt(9)
            run.font.bold = True; run.font.color.rgb = WHITE
        for ri, row in enumerate(rows):
            fill_c = TABLE_R if ri % 2 == 0 else WHITE
            for ci in range(n_cols):
                val = row[ci] if ci < len(row) else ""
                cell = tbl.cell(ri + 1, ci)
                cell.fill.solid(); cell.fill.fore_color.rgb = fill_c
                cell.margin_left = Cm(0.20)
                p = cell.text_frame.paragraphs[0]
                run = p.runs[0] if p.runs else p.add_run()
                run.text = str(val)
                run.font.name = POPPINS
                run.font.size = Pt(FS_CARD_B)
                run.font.color.rgb = BLACK

    def _stack(items, x, w, top, total_h, gap=0.30):
        """Stack items vertically with equal heights and a small gap between."""
        if not items:
            return
        n = len(items)
        item_h = max((total_h - gap * (n - 1)) / n, 0.5)
        for i, item in enumerate(items):
            y = top + i * (item_h + gap)
            kind = item.get("kind")
            if kind == "text":
                _render_text(x, y, w, item_h, item)
            elif kind == "table":
                _render_table(x, y, w, item_h, item)
            elif kind == "image":
                _image_panel(slide, x, y, w, item_h,
                             item.get("image_path"), label="IMAGE")

    if columns_spec:
        widths = [max(float(c.get("width", 1)), 0.1) for c in columns_spec]
        total_w = sum(widths)
        gap = 0.40
        available = G["cw"] - gap * (len(columns_spec) - 1)
        col_x = G["ml"]
        for i, col in enumerate(columns_spec):
            col_w = available * widths[i] / total_w
            _stack(col.get("elements", []) or [], col_x, col_w, content_top, content_h)
            col_x += col_w + gap
    elif image_like and text_like:
        # Two-column split.
        # Images take the full right-column height (panel goes edge to edge, like
        # content_right_half) so visuals breathe.
        _stack(text_like,  text_x, text_w, content_top, content_h)
        if len(image_like) == 1 and image_like[0].get("kind") == "image":
            # Full-bleed right panel (top:0 → bottom edge) to match the existing
            # half-panel layouts when there's a single hero image.
            _image_panel(slide, img_x, 0, img_w, SLIDE_H.cm,
                         image_like[0].get("image_path"), label="IMAGE")
        else:
            _stack(image_like, img_x, img_w, content_top, content_h)
    elif image_like and not text_like:
        # Grid the images across the full content area.
        n = len(image_like)
        if n == 1:
            _image_panel(slide, G["ml"], content_top, G["cw"], content_h,
                         image_like[0].get("image_path"), label="IMAGE")
        elif n == 2:
            half = (G["cw"] - 0.30) / 2
            for i, item in enumerate(image_like):
                _image_panel(slide, G["ml"] + i * (half + 0.30),
                             content_top, half, content_h,
                             item.get("image_path"), label="IMAGE")
        else:
            cols = 2
            rows = (n + cols - 1) // cols
            cell_w = (G["cw"] - 0.30 * (cols - 1)) / cols
            cell_h = (content_h - 0.30 * (rows - 1)) / rows
            for i, item in enumerate(image_like):
                r, c = divmod(i, cols)
                _image_panel(slide,
                             G["ml"] + c * (cell_w + 0.30),
                             content_top + r * (cell_h + 0.30),
                             cell_w, cell_h,
                             item.get("image_path"), label="IMAGE")
    else:
        # Text/table only — full width stack.
        _stack(text_like, G["ml"], G["cw"], content_top, content_h)

    _footer(slide, client, year, deck_label, dark=False)


# ═══════════════════════════════════════════════════════════════════════
# BRIEF PARSER  (Claude API)
# ═══════════════════════════════════════════════════════════════════════

PARSE_SYSTEM = """
You are a presentation content parser for The Thoughtful Agency.
Convert a free-form brief into structured JSON for the deck generator.
Return ONLY valid JSON — no markdown fences, no explanation.

━━━ THE TWO-FONT HEADING RULE — READ THIS FIRST ━━━

Every content slide (all types except cover, section, closing) uses a two-line
heading system. POPPINS BOLD ALWAYS COMES FIRST (line 1, punchy). KAISEI DECOL
FOLLOWS (line 2, elegant elaboration). The generator appends a blue full stop
to the END of line 2 automatically — never include it yourself.

  headline  →  line 1 — Poppins Bold           →  punchy, direct, sentence case (NO closing dot)
  subline   →  line 2 — Kaisei Decol Regular   →  elegant elaboration, sentence case

BOTH fields are MANDATORY on every content, callout, stats, and table slide.
NEVER leave either blank on those slide types.

CORRECT EXAMPLES — copy this style exactly:
  headline: "E-commerce growth"                subline: "thoughtfully delivered"
  headline: "Test. Learn. Scale. Repeat"       subline: "our growth loop"
  headline: "CTR up 42%"                       subline: "against industry benchmark"
  headline: "Three new case studies"           subline: "what we shipped this quarter"
  headline: "Confirmed FY26–27 pricing"        subline: "service tiers and investment"
  headline: "Q1 to Q4 milestones"              subline: "the year ahead"
  headline: "What worked"                      subline: "insights from FY25–26"
  headline: "Pillars for the channel"          subline: "how we'll grow"

RULES:
  - headline: 3–6 words, sentence case, Poppins Bold (punchy/direct, line 1)
  - subline:  3–7 words, sentence case, Kaisei Decol (elegant elaboration, line 2)
  - Do NOT end subline with a period — the generator appends the blue full stop automatically
  - Do NOT split one sentence across both — they must work as a visual pair (punchy → elaborate)
  - NEVER leave headline or subline blank on a content/callout/stats/table slide

━━━ JSON SCHEMA ━━━

{
  "deck_type": "pitch_deck | proposal | case_study | report | presentation | strategy",
  "title": "Deck title in sentence case",
  "client": "Client name (leave blank for internal decks — do NOT use the agency name)",
  "date": "Month YYYY",
  "deck_label": "SHORT FOOTER LABEL e.g. PITCH DECK or WEB DEV FY PLAN",
  "slides": [
    {
      "type": "cover | section | callout_dark | callout_light | content_split |
               content_3col | content_4col | content_2x2 | content_list |
               table | stats | closing |
               image_right_third | image_left_third | content_right_half |
               content_left_half | full_page_data | timeline | block_list |
               our_team | freeform",

      "eyebrow_bold":    "CATEGORY WORD",
      "eyebrow_regular": "descriptor phrase",

      "title":    "(cover only) deck name",
      "subtitle": "(cover only) client name or leave blank for internal",

      "headline": "Poppins Bold line 1 — punchy, sentence case, 3–6 words  ← MANDATORY on content slides",
      "subline":  "Kaisei Decol line 2 — elegant elaboration, sentence case, 3–7 words  ← MANDATORY on content slides",

      "body": "Single supporting paragraph — max 35 words",

      "right_blocks": [
        { "heading": "Block heading, 4–7 words", "label": "TAKEAWAY", "body": "Max 25 words." }
      ],

      "columns": [
        {
          "heading": "Column heading",
          "label":   "OPPORTUNITY",
          "body":    "Column body, max 25 words.",
          "subheading": "optional blue sub for content_list only",
          "bullets": ["Bullet one, max 10 words", "Bullet two"]
        }
      ],

      "boxes": [
        { "heading": "Box heading", "body": "Box body, max 20 words." }
      ],

      "bullets": ["Item 1", "Item 2"],

      "stat":    "42%",
      "context": "lower than industry benchmark",

      "table": {
        "headers": ["Column 1", "Column 2"],
        "rows":    [["Value", "Value"]]
      },

      "intro":   "Next Steps",
      "items":   ["Briefing", "Strategy", "Partnership"],
      "tagline": "LET'S MAKE IT THOUGHTFUL",

      "image_path":    "(image_* / content_*_half / full_page_data) optional path to an image",
      "subheading":    "(timeline / block_list / our_team) one-line subhead under heading pair",

      "blocks": [
        { "subheading": "PRINCIPLE LABEL", "body": "One-line statement, max 18 words." }
      ],

      "team": [
        { "name": "First Last", "title": "Role", "description": "One line bio." }
      ],
      "extended_team": [
        { "name": "First Last", "title": "Role", "description": "One line bio." }
      ],
      "left_label":  "(our_team) heading for left panel — defaults to CORE TEAM",
      "right_label": "(our_team) heading for right panel — defaults to EXTENDED TEAM",
      "right_subheading": "(our_team, no extended_team) subhead for the right copy block",
      "right_body":  "(our_team, no extended_team) body copy for the right block, max 60 words",

      "elements": [
        { "kind": "text",  "heading": "(optional)", "text": "preserved body copy" },
        { "kind": "image", "image_path": "/abs/path/to/extracted.png" },
        { "kind": "table", "headers": ["..."], "rows": [["..."]] }
      ]
    }
  ]
}

━━━ SLIDE TYPE SELECTION ━━━

  cover             → always first. title = deck name. subtitle = client (blank if internal).
  closing           → always last. items = 2–3 SHORT action steps (1–4 words each, e.g.
                      "Briefing", "Strategy", "Partnership" — NOT full sentences).
                      tagline = short sign-off (e.g. "LET'S MAKE IT THOUGHTFUL").
  section           → section divider. title ALL CAPS. body = one-line descriptor. No heading pair.
  callout_dark      → dark bg. one bold insight. headline + subline BOTH required.
  callout_light     → light bg. brand positioning. headline + subline BOTH required.
  content_split     → left = heading pair + body. right = 2–3 blocks (heading + label + body).
  content_3col      → 3 numbered cards. use for pillars / steps / services.
  content_4col      → 4 numbered cards. use for 4-part frameworks.
  content_2x2       → 2×2 grid. use for 4-item comparisons.
  content_list      → 4 columns with bullets. use for weekly or quarterly plans.
  stats             → oversized metric on dark bg. stat + context both required.
  table             → left text + right data table.
  image_right_third → text left two-thirds + full-bleed image right third.
                      Use for feature spotlights with one strong supporting image.
                      Optional image_path; placeholder otherwise.
  image_left_third  → mirror of above. Image left, text right. Same use case.
  content_right_half→ text left half + full-bleed image/chart panel right half.
                      Use when the supporting visual deserves equal weight to the copy
                      (screenshots, dashboards, big product imagery).
  content_left_half → mirror of above. Visual left, text right.
  full_page_data    → SINGLE-LINE Poppins Bold headline only (NO subline), then
                      one full-width panel below (23.8 × 10.21 cm). The only
                      content slide type without a headline pair. Use for a
                      full-page chart, diagram, large data viz, or table.
                      Pass `table` for a data table; otherwise `image_path`
                      (or placeholder). Any `subline` is ignored.
  timeline          → 3–5 numbered cards on a horizontal blue timeline.
                      Use for process steps, phased rollouts, quarterly roadmaps.
                      items[] each with subheading + body (and/or bullets).
  block_list        → 2–4 horizontally stacked blocks on the LEFT HALF (right half intentionally
                      left empty for breathing room). Use for principles, value props,
                      manifesto items. blocks[] each with subheading (label) + body.
  our_team          → two panels side by side. Left = up to 5 team members (name, title,
                      description, auto-generated initials avatar). Right = either a second
                      `extended_team` list, OR a `right_subheading` + `right_body` copy block.
                      Use for credentials, team intros, capability summaries.
  freeform          → MODE-C FALLBACK ONLY. Brand-locked frame (eyebrow + footer mandatory,
                      optional headline pair). Interior driven by `elements` array — each
                      element is {kind: "text"|"image"|"table", ...}. Auto-laid out:
                      text/tables in the left column (10.94 cm), images full-bleed in the
                      right column (12.7 cm). Use ONLY when reformatting a source slide whose
                      content shape does not match any other template. Never reach for
                      freeform when authoring a new deck — pick a specific template instead.

━━━ CLIENT FIELD RULE ━━━

  If the deck is internal (no external client), set "client" to "" (empty string).
  NEVER set client to "The Thoughtful Agency" or any variation of the agency name —
  the footer already includes the agency name and will duplicate it.

━━━ CONTENT DENSITY ━━━

  body text:          max 35 words
  right_blocks body:  max 25 words, max 3 blocks per slide
  columns body:       max 25 words, max 3 bullets, max 4 columns
  boxes body:         max 20 words
  bullets:            max 4 items, max 10 words each
  closing items:      max 4 items, 1–4 words each — these are labels not sentences
  deck_label:         2–4 words ALL CAPS
  block_list blocks:  2–4 blocks, subheading 2–4 words, body max 18 words
  timeline items:     3–5 items, subheading 2–5 words, body max 20 words OR up to 3 bullets
  team members:       up to 5 per panel; description max 12 words per person

━━━ TEMPLATE VARIETY (MANDATORY) ━━━

  A deck must use a MIX of templates — never lean on a single layout.

  HARD RULES:
    1. No single slide type may exceed 35 % of the slides in a deck.
       (For a 10-slide deck: max 3 instances of any one type.)
    2. Beyond cover + closing, use at least 4 DIFFERENT content slide types
       in any deck of 6+ slides.
    3. content_split is OVERUSED — prefer a more specific layout whenever
       the content fits. Reach for content_split only when the slide genuinely
       needs left heading+body + 2–3 right-side blocks. If the slide is
       "heading + supporting image" → use image_right_third / image_left_third.
       If the slide is "heading + chart or screenshot" → use content_right_half
       / content_left_half. If it's a 3-step process → content_3col or
       timeline. If it's principles → block_list. If it's team intros → our_team.

  When planning the deck, FIRST decide what each slide is communicating, THEN
  match it to the most specific template available. Audit the final slide list
  before emitting JSON — if any one template appears more than the 35 % cap,
  swap some instances for the next-best-fitting layout.
"""


def parse_brief(brief_text: str) -> dict:
    client_api = anthropic.Anthropic()
    msg = client_api.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=PARSE_SYSTEM,
        messages=[{"role": "user", "content": brief_text}]
    )
    raw = msg.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$",          "", raw)
    return json.loads(raw)


# ═══════════════════════════════════════════════════════════════════════
# DECK BUILDER
# ═══════════════════════════════════════════════════════════════════════

BUILDERS = {
    "cover":              build_cover,
    "section":            build_section,
    "callout_dark":       build_callout_dark,
    "callout_light":      build_callout_light,
    "content_split":      build_content_split,
    "content_3col":       lambda prs, s, c, y, d: build_content_cards(prs, s, c, y, d, 3),
    "content_4col":       lambda prs, s, c, y, d: build_content_cards(prs, s, c, y, d, 4),
    "content_2x2":        build_content_2x2,
    "content_list":       build_content_list,
    "stats":              build_stats,
    "table":              build_table,
    "closing":            build_closing,
    # ── added May 2026 ─────────────────────────────────────────────────
    "image_right_third":  build_image_right_third,
    "image_left_third":   build_image_left_third,
    "content_right_half": build_content_right_half,
    "content_left_half":  build_content_left_half,
    "full_page_data":     build_full_page_data,
    "timeline":           build_timeline,
    "block_list":         build_block_list,
    "our_team":           build_our_team,
    # ── added for Mode C reformat fallback ─────────────────────────────
    "freeform":           build_freeform,
}


def build_deck(spec: dict) -> Path:
    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H

    client     = spec.get("client", "")
    date_str   = spec.get("date", str(datetime.now().year))
    deck_label = spec.get("deck_label", spec.get("title", "DECK")).upper()

    m    = re.search(r"\b(20\d\d)\b", str(date_str))
    year = m.group(1) if m else str(datetime.now().year)

    for slide_spec in spec.get("slides", []):
        stype   = slide_spec.get("type", "content_split")
        builder = BUILDERS.get(stype, build_content_split)
        builder(prs, slide_spec, client, year, deck_label)

    safe_client = re.sub(r"[^\w]", "_", client.upper()) if client else "TTA"
    safe_title  = re.sub(r"[^\w\s]", "", spec.get("title", "Deck")).replace(" ", "_")
    filename    = f"{safe_client}_{safe_title}_{year}.pptx"
    out_path    = Path.home() / "Desktop" / filename
    prs.save(str(out_path))
    return out_path


# ═══════════════════════════════════════════════════════════════════════
# GOOGLE SLIDES UPLOAD
# ═══════════════════════════════════════════════════════════════════════

def upload_to_google_slides(pptx_path: Path, title: str) -> Optional[str]:
    """
    Upload pptx_path to Google Drive, auto-converting to Google Slides.
    Returns the edit URL, or None if credentials are missing.

    First-time setup:
      1. Google Cloud Console → new project → Enable Google Drive API
      2. Create OAuth 2.0 Desktop credentials → download as credentials.json
      3. Save to: deck-tool/credentials/credentials.json
      4. Run once — browser opens for one-time auth, saves token.json
    """
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError:
        print("⚠  Google libraries not installed.")
        print("   Run: pip install google-auth-oauthlib google-api-python-client")
        return None

    SCOPES     = ["https://www.googleapis.com/auth/drive.file"]
    creds_path = SCRIPT_DIR / "credentials" / "credentials.json"
    token_path = SCRIPT_DIR / "credentials" / "token.json"

    if not creds_path.exists():
        print(f"⚠  Google credentials not found at: {creds_path}")
        print("   See upload_to_google_slides() docstring for setup instructions.")
        return None

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow  = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json())

    service = build("drive", "v3", credentials=creds)
    media   = MediaFileUpload(
        str(pptx_path),
        mimetype="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        resumable=True,
    )
    result  = service.files().create(
        body={"name": title, "mimeType": "application/vnd.google-apps.presentation"},
        media_body=media,
        fields="id",
    ).execute()
    return f"https://docs.google.com/presentation/d/{result['id']}/edit"


# ═══════════════════════════════════════════════════════════════════════
# CLI ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="TTA Deck Generator")
    parser.add_argument("brief",       nargs="?",           help="Free-form brief text")
    parser.add_argument("--file",      "-f",                help="Path to .txt brief file")
    parser.add_argument("--json",      "-j",                help="Path to pre-parsed JSON spec")
    parser.add_argument("--no-upload", action="store_true", help="Skip Google Slides upload")
    args = parser.parse_args()

    if args.json:
        spec = json.loads(Path(args.json).read_text())
        print(f"Loaded spec from {args.json}")
    else:
        if args.file:
            brief_text = Path(args.file).read_text()
        elif args.brief:
            brief_text = args.brief
        elif not sys.stdin.isatty():
            brief_text = sys.stdin.read()
        else:
            parser.print_help()
            sys.exit(1)

        print("Parsing brief with Claude...")
        spec = parse_brief(brief_text)

        spec_out = Path.home() / "Desktop" / "deck_spec_last.json"
        spec_out.write_text(json.dumps(spec, indent=2))
        print(f"  Spec saved → {spec_out}")

    n_slides = len(spec.get("slides", []))
    print(f"Building '{spec.get('title', 'Deck')}' for "
          f"{spec.get('client', 'internal') or 'internal'} ({n_slides} slides)...")
    pptx_path = build_deck(spec)
    print(f"✓ PPTX saved → {pptx_path}")

    if not args.no_upload:
        title = f"{spec.get('title', 'Deck')} — {spec.get('client', 'TTA')}"
        print("Uploading to Google Slides...")
        url = upload_to_google_slides(pptx_path, title)
        if url:
            print(f"✓ Google Slides → {url}")
        else:
            print("  Google Slides upload skipped (see above).")

    return str(pptx_path)


if __name__ == "__main__":
    main()
