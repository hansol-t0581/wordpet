#!/usr/bin/env python3
"""One-shot Direction B edit: land the Chico species redesign in MASTER-DESIGN.pptx.

Kept in the repo as the record of what this session did to the deck (the
protocol forbids regenerating it, so every deck change has to be a surgical,
reviewable script). Re-running is safe: it is idempotent.

  - LIB-PETS: repoint pet:egg/baby/teen/adult at the new art in design/assets/.
    Position and row height are the teacher's layout and are preserved; only the
    width moves, to match each new image's aspect so PowerPoint cannot squash it.
  - TOKENS: restate the plumage ramp (m/H/G/g/d) mint -> cream, and add the five
    keys the species introduced (V/U/u lavender underside, E/n brown mask).

Run:  python3 design/tools/apply_pet_redesign.py
Then: python3 design/tools/extract_design.py --update-baselines
"""
import copy
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[2]
DECK = ROOT / "MASTER-DESIGN.pptx"
ASSETS = ROOT / "design/assets"

ROW_H = Pt(118)  # the LIB-PETS row height the teacher laid out; do not change

# key -> (new fill, note text). Only keys whose meaning or value moved.
RESTATED = {
    "m": ("FFFDF5", "m\ncrown light"),
    "H": ("F7F1E0", "H\nhighlight"),
    "G": ("E9DCC0", "G\nplumage main"),
    "g": ("C8B899", "g\nplumage shade"),
    "d": ("9B8B73", "d\ndeep shade"),
}

# key -> (x, y, fill, note text). Continues the existing 4-up grid: columns at
# 16/108/200/292, rows stepping 56pt, first free rows are 694 and 750.
ADDED = {
    "V": (16, 694, "E7E1F2", "V\nunder light"),
    "U": (108, 694, "C9BEDD", "U\nunder main"),
    "u": (200, 694, "A294BD", "u\nunder shade"),
    "E": (292, 694, "A8896A", "E\nmask light"),
    "n": (16, 750, "634D38", "n\nmask deep"),
}


def slide_by_name(prs, name):
    for s in prs.slides:
        if s._element.cSld.get("name") == name:
            return s
    sys.exit(f"slide {name!r} not found — has the deck been restructured?")


def by_name(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    return None


def replace_picture(slide, pic, path):
    """Swap a picture's image without disturbing the shape, its name or z-order."""
    part, rId = slide.part.get_or_add_image_part(str(path))
    pic._element.blipFill.blip.rEmbed = rId
    return part.image


def main():
    if not DECK.exists():
        sys.exit(f"{DECK} missing")
    prs = Presentation(str(DECK))

    # ---- LIB-PETS: new art in the existing rows ----
    pets = slide_by_name(prs, "LIB-PETS")
    for stage in ("egg", "baby", "teen", "adult"):
        pic = by_name(pets, f"pet:{stage}")
        if pic is None:
            sys.exit(f"pet:{stage} not found on LIB-PETS")
        img = replace_picture(pets, pic, ASSETS / f"pet-{stage}.png")
        w, h = img.size
        pic.height = ROW_H
        pic.width = Pt(round(118 * (w / h), 1))
        # the caption under each picture is sized to it; keep them aligned
        cap = by_name(pets, f"note:pet-{stage}-34")
        if cap is not None:
            cap.width = pic.width
        print(f"  pet:{stage:5} -> {w}x{h}px, box {pic.width.pt:.1f}x{pic.height.pt:.0f}pt")

    # ---- TOKENS: the palette the new species actually uses ----
    tokens = slide_by_name(prs, "TOKENS")
    for key, (fill, note) in RESTATED.items():
        sw = by_name(tokens, f"petcolor:{key}")
        if sw is None:
            sys.exit(f"petcolor:{key} not found on TOKENS")
        sw.fill.solid()
        sw.fill.fore_color.rgb = RGBColor.from_string(fill)
        lbl = by_name(tokens, f"note:pk-{key}")
        if lbl is not None and lbl.text_frame.text.strip() != note:
            # rewrite the runs in place so the teacher's type styling survives
            paras = lbl.text_frame.paragraphs
            for para, line in zip(paras, note.split("\n")):
                if para.runs:
                    para.runs[0].text = line
                    for extra in para.runs[1:]:
                        extra.text = ""
        print(f"  petcolor:{key} -> #{fill}")

    # templates to clone, so new swatches inherit the existing styling exactly
    tpl_sw = by_name(tokens, "petcolor:S")
    tpl_lbl = by_name(tokens, "note:pk-S")
    spTree = tokens.shapes._spTree
    for key, (x, y, fill, note) in ADDED.items():
        if by_name(tokens, f"petcolor:{key}") is not None:
            print(f"  petcolor:{key} already present — skipping")
            continue
        el = copy.deepcopy(tpl_sw._element)
        spTree.append(el)
        sw = by_name(tokens, tpl_sw.name)  # the clone is now the last match
        for cand in tokens.shapes:
            if cand._element is el:
                sw = cand
                break
        sw.name = f"petcolor:{key}"
        sw.left, sw.top, sw.width, sw.height = Pt(x), Pt(y), Pt(36), Pt(28)
        sw.fill.solid()
        sw.fill.fore_color.rgb = RGBColor.from_string(fill)

        lel = copy.deepcopy(tpl_lbl._element)
        spTree.append(lel)
        lbl = None
        for cand in tokens.shapes:
            if cand._element is lel:
                lbl = cand
                break
        lbl.name = f"note:pk-{key}"
        lbl.left, lbl.top, lbl.width, lbl.height = Pt(x + 40), Pt(y - 2), Pt(50), Pt(34)
        for para, line in zip(lbl.text_frame.paragraphs, note.split("\n")):
            if para.runs:
                para.runs[0].text = line
                for extra in para.runs[1:]:
                    extra.text = ""
        print(f"  + petcolor:{key} #{fill} at ({x}, {y})")

    prs.save(str(DECK))
    print(f"saved {DECK.name}")


if __name__ == "__main__":
    main()
