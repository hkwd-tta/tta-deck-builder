#!/usr/bin/env python3
"""
TTA Deck Extractor — Mode C support.

Walks a source .pptx and emits a JSON map of every slide's text frames,
tables, and embedded images. Images are written to
~/Desktop/deck_extract_images/ and referenced by absolute path in the JSON.

The deck skill (Mode C) consumes this map to classify each source slide
against a TTA template, then writes a normal deck spec for generate_deck.py.

Usage:
  python3 extract_pptx.py <path-to-source.pptx>
  python3 extract_pptx.py <path> --label acme --out ~/Desktop/deck_extract_last.json
"""

import sys, json, argparse
from pathlib import Path
from typing import Optional, List, Dict

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


IMG_DIR_DEFAULT = Path.home() / "Desktop" / "deck_extract_images"
OUT_DEFAULT     = Path.home() / "Desktop" / "deck_extract_last.json"


def emu_to_cm(emu) -> float:
    if emu is None:
        return 0.0
    return round(int(emu) / 360000, 2)


def _max_font_pt(text_frame) -> Optional[float]:
    sizes = []
    for p in text_frame.paragraphs:
        for r in p.runs:
            if r.font.size is not None:
                sizes.append(r.font.size.pt)
    return max(sizes) if sizes else None


def _role_hint(text: str, font_pt: Optional[float]) -> str:
    """Rough guess at the role of a text block so the skill has a starting point."""
    if not text.strip():
        return "blank"
    if font_pt is not None:
        if font_pt >= 30:
            return "title"
        if font_pt >= 18:
            return "subtitle"
        if font_pt >= 12:
            return "body"
        return "caption"
    word_count = len(text.split())
    if word_count <= 6:
        return "title"
    if word_count <= 14:
        return "subtitle"
    return "body"


def _extract_text(text_frame) -> str:
    """Read paragraphs in order, preserving line breaks."""
    lines = []
    for p in text_frame.paragraphs:
        run_text = "".join(r.text for r in p.runs)
        line = (run_text or p.text or "").strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def _walk_shapes(shape_iter):
    """Flatten group shapes into individual leaf shapes."""
    for sh in shape_iter:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _walk_shapes(sh.shapes)
        else:
            yield sh


def extract(pptx_path: Path, label: str, img_dir: Path) -> dict:
    img_dir.mkdir(parents=True, exist_ok=True)
    for f in img_dir.glob(f"{label}_*"):
        try:
            f.unlink()
        except OSError:
            pass

    prs = Presentation(str(pptx_path))
    slides_out = []

    for s_idx, slide in enumerate(prs.slides, start=1):
        text_blocks: List[Dict] = []
        images:      List[Dict] = []
        tables:      List[Dict] = []

        shapes = list(_walk_shapes(slide.shapes))
        # Reading order: top-to-bottom, then left-to-right.
        shapes.sort(key=lambda sh: (
            int(sh.top) if sh.top is not None else 0,
            int(sh.left) if sh.left is not None else 0,
        ))

        for sh in shapes:
            stype = getattr(sh, "shape_type", None)

            # ── Picture ──────────────────────────────────────────────
            if stype == MSO_SHAPE_TYPE.PICTURE:
                try:
                    blob = sh.image.blob
                    ext  = sh.image.ext or "png"
                except Exception:
                    continue
                img_idx = len(images) + 1
                out_name = f"{label}_slide{s_idx:02d}_img{img_idx:02d}.{ext}"
                out_path = img_dir / out_name
                out_path.write_bytes(blob)
                images.append({
                    "path":      str(out_path),
                    "left_cm":   emu_to_cm(sh.left),
                    "top_cm":    emu_to_cm(sh.top),
                    "width_cm":  emu_to_cm(sh.width),
                    "height_cm": emu_to_cm(sh.height),
                })
                continue

            # ── Table ────────────────────────────────────────────────
            if getattr(sh, "has_table", False):
                tbl = sh.table
                rows = []
                for row in tbl.rows:
                    rows.append([cell.text.strip() for cell in row.cells])
                if rows:
                    headers = rows[0]
                    body_rows = rows[1:] if len(rows) > 1 else []
                    tables.append({
                        "headers":   headers,
                        "rows":      body_rows,
                        "left_cm":   emu_to_cm(sh.left),
                        "top_cm":    emu_to_cm(sh.top),
                        "width_cm":  emu_to_cm(sh.width),
                        "height_cm": emu_to_cm(sh.height),
                    })
                continue

            # ── Text-bearing shape ───────────────────────────────────
            if getattr(sh, "has_text_frame", False):
                text = _extract_text(sh.text_frame)
                if not text:
                    continue
                fpt = _max_font_pt(sh.text_frame)
                text_blocks.append({
                    "text":         text,
                    "max_font_pt":  fpt,
                    "role_hint":    _role_hint(text, fpt),
                    "left_cm":      emu_to_cm(sh.left),
                    "top_cm":       emu_to_cm(sh.top),
                    "width_cm":     emu_to_cm(sh.width),
                    "height_cm":    emu_to_cm(sh.height),
                })

        # Speaker notes (so nothing is lost)
        notes = ""
        try:
            if slide.has_notes_slide:
                notes = _extract_text(slide.notes_slide.notes_text_frame)
        except Exception:
            pass

        slides_out.append({
            "index":       s_idx,
            "text_blocks": text_blocks,
            "images":      images,
            "tables":      tables,
            "notes":       notes,
        })

    return {
        "source_pptx": str(pptx_path),
        "slide_count": len(slides_out),
        "image_dir":   str(img_dir),
        "slides":      slides_out,
    }


def main():
    ap = argparse.ArgumentParser(
        description="Extract text/images from a .pptx for TTA Mode C reformatting."
    )
    ap.add_argument("pptx", help="Path to the source .pptx")
    ap.add_argument("--label", default="src",
                    help="Short filename prefix for extracted images (default: src)")
    ap.add_argument("--out", default=str(OUT_DEFAULT),
                    help=f"Output JSON path (default: {OUT_DEFAULT})")
    ap.add_argument("--img-dir", default=str(IMG_DIR_DEFAULT),
                    help=f"Directory for extracted images (default: {IMG_DIR_DEFAULT})")
    args = ap.parse_args()

    src = Path(args.pptx).expanduser().resolve()
    if not src.exists():
        print(f"error: file not found: {src}", file=sys.stderr)
        sys.exit(1)
    if src.suffix.lower() != ".pptx":
        print(f"error: expected a .pptx file, got: {src.suffix}", file=sys.stderr)
        sys.exit(1)

    data = extract(src, args.label, Path(args.img_dir).expanduser())
    out_path = Path(args.out).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2))

    print(f"✓ Extracted {data['slide_count']} slide(s) from {src.name}")
    print(f"  JSON  → {out_path}")
    print(f"  Images → {data['image_dir']}")


if __name__ == "__main__":
    main()
