# 2026-07-17 widescreen refit of MASTER-DESIGN.pptx (teacher-requested).
#
# - Canvas 390x844 (portrait phone) -> 1600x900 (16:9 for a landscape monitor).
# - New slide-master layout "Game stage": bordered 390x844 frame centred on the
#   canvas; all LAYOUT-* slides repointed to it. Inside the frame 1 pt = 1 game
#   px still holds; the extractor subtracts the frame origin so sync semantics
#   are unchanged.
# - LIB-PETS gains a dimension table: one column per stage, cell = the stage's
#   maximum on-stage footprint at 2x; the sprite must fit its cell.
# - Scene slides now carry two pictures split at the horizon: sky (static
#   backdrop) and belt (the pet's roam arena, props baked in). Sources are
#   pet-free re-exports.
# - LIB-PROPS slide removed; props are flattened into the belt images.
#
# Like apply_pet_redesign.py this is a surgical, idempotent-ish record of one
# deliberate restructure — NOT a generator. Run once; keep for provenance.

import copy
import json
import os
import re
import shutil
import zipfile

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # design/
PROJECT = os.path.dirname(ROOT)
ASSETS = os.path.join(ROOT, "assets")
PPTX = os.path.join(PROJECT, "MASTER-DESIGN.pptx")
MANIFEST = os.path.join(ROOT, "manifest.json")

PAGE_W, PAGE_H = 1600, 900
STAGE_W, STAGE_H = 390, 844
ORIGIN_X = (PAGE_W - STAGE_W) // 2          # 605
ORIGIN_Y = (PAGE_H - STAGE_H) // 2          # 28

INK, INK_SOFT, LINE = "3B3648", "7A748A", "E3E0D8"
MARGIN_TINT = "EDEAE2"

# Chico stage bounds measured from the live game (stageSize x scale x 390/320).
STAGE_DIMS = {
    "egg":   {"grid": (24, 28), "stage": (73.1, 85.3)},
    "baby":  {"grid": (28, 31), "stage": (85.3, 94.5)},
    "teen":  {"grid": (32, 42), "stage": (97.5, 128.0)},
    "adult": {"grid": (36, 51), "stage": (109.7, 155.4)},
}
TABLE_SCALE = 2  # cells drawn at 2x so the small stages stay readable

SCENES = [("meadow", "bg-meadow"), ("beach", "bg-beach"),
          ("sakura", "bg-sakura"), ("space", "bg-space")]
# split scene display geometry at stage scale (390 wide): 292/693 & 401/693
SKY_DISP_H = 356
BELT_DISP_H = 488


def emu(v):
    return Emu(round(v * 12700))


def hexc(s):
    return RGBColor.from_string(s)


def by_name(slide):
    d = {}
    for sp in slide.shapes:
        d.setdefault(sp.name, []).append(sp)
    return d


def slide_named(prs, name):
    for s in prs.slides:
        if s._element.cSld.get("name") == name:
            return s
    return None


def remove_shape(sp):
    sp._element.getparent().remove(sp._element)


def add_text(slide, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="note:text"):
    tb = slide.shapes.add_textbox(emu(x), emu(y), emu(w), emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Emu(12700))
    tf.vertical_anchor = anchor
    for i, (text, size, bold, color) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = "Arial"
        r.font.color.rgb = hexc(color)
    tb.name = name
    return tb


def set_cell(cell, lines, fill="FFFFFF"):
    cell.fill.solid()
    cell.fill.fore_color.rgb = hexc(fill)
    tf = cell.text_frame
    tf.word_wrap = True
    for i, (text, size, bold, color) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = "Arial"
        r.font.color.rgb = hexc(color)


# --------------------------------------------------------------------------
# PASS 1 — python-pptx content restructure
# --------------------------------------------------------------------------

def pass1():
    prs = Presentation(PPTX)
    prs.slide_width = emu(PAGE_W)
    prs.slide_height = emu(PAGE_H)

    # ---- delete LIB-PROPS ------------------------------------------------
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        rId = sldId.rId
        part = prs.part.related_part(rId)
        name = part._element.cSld.get("name")
        if name == "LIB-PROPS":
            sldIdLst.remove(sldId)
            prs.part.drop_rel(rId)
            print("removed slide LIB-PROPS")

    # ---- shift all LAYOUT-* slide content into the stage frame -----------
    layout_titles = {
        "LAYOUT-HOME": "Home tab",
        "LAYOUT-REVIEW-QUESTION": "Study — multiple choice",
        "LAYOUT-REVIEW-INTRO": "Study — new word card",
        "LAYOUT-REVIEW-SUMMARY": "Study — session results",
        "LAYOUT-COLLECTION": "Collection tab",
        "LAYOUT-GACHA": "Gacha tab",
        "LAYOUT-SETTINGS": "Settings tab",
        "LAYOUT-OVERLAYS": "Toasts & pop-ups",
    }
    for lname, title in layout_titles.items():
        s = slide_named(prs, lname)
        for sp in list(s.shapes):
            if sp.name == "note:offslide-title":
                remove_shape(sp)
                continue
            sp.left = Emu(sp.left + emu(ORIGIN_X))
            sp.top = Emu(sp.top + emu(ORIGIN_Y))
        add_text(s, 24, 40, 540, 34, [(title, 20, True, INK)], name="note:margin-title")
        add_text(s, 24, 82, 540, 120, [
            ("The framed area is the phone screen — 1 point = 1 game pixel.", 11, False, INK_SOFT),
            ("Move, resize, recolor or retype anything inside it, save, then tell", 11, False, INK_SOFT),
            ("Claude: “sync the master design”.", 11, True, INK_SOFT),
        ], name="note:margin-hint")

    # ---- LAYOUT-HOME: swap stale stage art for the pet-free composite ----
    full = os.path.join(ASSETS, "scene-meadow-full.png")
    sky = Image.open(os.path.join(ASSETS, "scene-meadow-sky.png"))
    belt = Image.open(os.path.join(ASSETS, "scene-meadow-belt.png"))
    comp = Image.new("RGB", (sky.width, sky.height + belt.height))
    comp.paste(sky, (0, 0))
    comp.paste(belt, (0, sky.height))
    comp.save(full)
    s = slide_named(prs, "LAYOUT-HOME")
    shapes = by_name(s)
    old = shapes["home:pet-stage"][0]
    remove_shape(old)
    pic = s.shapes.add_picture(full, emu(ORIGIN_X), emu(ORIGIN_Y), emu(STAGE_W), emu(STAGE_H))
    pic.name = "home:pet-stage"
    pic._element.addprevious(pic._element)  # no-op ordering guard
    # send to back so HUD shapes stay visible
    spTree = pic._element.getparent()
    spTree.remove(pic._element)
    spTree.insert(2, pic._element)

    # collection preview picture
    s = slide_named(prs, "LAYOUT-COLLECTION")
    shapes = by_name(s)
    if "ref:preview-scene" in shapes:
        oldp = shapes["ref:preview-scene"][0]
        rect = (oldp.left, oldp.top, oldp.width, oldp.height)
        remove_shape(oldp)
        pv = s.shapes.add_picture(full, *rect)
        pv.crop_bottom = 0.35
        pv.name = "ref:preview-scene"
        spTree = pv._element.getparent()
        spTree.remove(pv._element)
        spTree.insert(3, pv._element)

    # overlays evolve sprite -> current Chico art
    s = slide_named(prs, "LAYOUT-OVERLAYS")
    shapes = by_name(s)
    if "ref:evolve-sprite" in shapes:
        oldp = shapes["ref:evolve-sprite"][0]
        top, h = oldp.top, oldp.height
        cx = oldp.left + oldp.width // 2
        remove_shape(oldp)
        with Image.open(os.path.join(ASSETS, "pet-adult.png")) as im:
            w = int(h * im.width / im.height)
        pv = s.shapes.add_picture(os.path.join(ASSETS, "pet-adult.png"), Emu(cx - w // 2), top, Emu(w), Emu(h))
        pv.name = "ref:evolve-sprite"

    # ---- README rewrite for landscape ------------------------------------
    s = slide_named(prs, "README")
    for sp in list(s.shapes):
        remove_shape(sp)
    add_text(s, 40, 30, 800, 60, [("WordPet — Master Design", 30, True, INK),
                                  ("This file drives the game's graphics & UI. Edit here, then ask Claude to sync.", 13, False, INK_SOFT)],
             name="note:readme-title")
    col1 = [
        ("HOW TO USE", 14, True, "2C7A4B"),
        ("1. Edit shapes on any slide: move, resize, recolor, retype, or replace a picture.", 11, False, INK),
        ("2. Save this file (keep its name and location).", 11, False, INK),
        ("3. Tell Claude: “sync the master design”. The game code is updated to match.", 11, False, INK),
        ("", 7, False, INK),
        ("LAYOUT SLIDES — THE FRAMED PHONE SCREEN", 14, True, "2C7A4B"),
        ("Slides named for a game tab show a phone-shaped frame in the middle:", 11, False, INK),
        ("everything inside it sits at its exact in-game position, 1 point = 1 game pixel.", 11, False, INK),
        ("Moving or resizing a shape inside the frame moves it in the game on sync.", 11, False, INK),
        ("The frame itself is part of the template — you can't select it by accident.", 11, False, INK),
        ("", 7, False, INK),
        ("SCENES — SKY AND BELT", 14, True, "2C7A4B"),
        ("Each scene is split at the horizon: SKY is the static backdrop; BELT is the", 11, False, INK),
        ("floor the pet roams. Decorations are baked into these images — replace an", 11, False, INK),
        ("image (or draw on it) and Claude repaints the game art to match.", 11, False, INK),
    ]
    col2 = [
        ("SHAPE NAMES ARE THE LINK TO THE CODE", 14, True, "2C7A4B"),
        ("Every element has a name — Home → Arrange → Selection Pane shows them.", 11, False, INK),
        ("Don't rename or delete named shapes. New shapes: give a clear name there,", 11, False, INK),
        ("or leave it and Claude will ask on sync.", 11, False, INK),
        ("", 7, False, INK),
        ("NAME PREFIXES", 14, True, "2C7A4B"),
        ("color:* / petcolor:*  — theme colors (recolor a swatch to re-theme)", 11, False, INK),
        ("pet:* / acc:*  — pixel art (replace picture → Claude redraws to match)", 11, False, INK),
        ("scene:*.sky / scene:*.belt  — scene halves (see left)", 11, False, INK),
        ("home:* review:* collection:* gacha:* settings:* fx:*  — layout mirrors", 11, False, INK),
        ("note:* / ref:*  — labels & helpers, ignored by sync, safe to move", 11, False, INK),
        ("", 7, False, INK),
        ("PET SPRITES", 14, True, "2C7A4B"),
        ("The pet table shows each stage's maximum size — a replacement sprite", 11, False, INK),
        ("must fit inside its cell. One ¾ view per stage; the game mirrors it to", 11, False, INK),
        ("walk left and derives the back view automatically.", 11, False, INK),
        ("", 7, False, INK),
        ("ADDING FEATURES", 14, True, "2C7A4B"),
        ("Ask for a new feature in chat — Claude builds it AND adds its graphics", 11, False, INK),
        ("to this file. It never needs rebuilding from scratch.", 11, False, INK),
    ]
    add_text(s, 40, 120, 730, 720, col1, name="note:readme-col1")
    add_text(s, 820, 120, 740, 740, col2, name="note:readme-col2")

    # ---- TOKENS relayout --------------------------------------------------
    s = slide_named(prs, "TOKENS")
    shapes = by_name(s)

    def order_keys(prefix, label_prefix):
        sw = [(sp.top, sp.left, sp.name.split(":", 1)[1]) for sp in s.shapes if sp.name.startswith(prefix)]
        sw.sort()
        return [k for _, _, k in sw]

    header = shapes.get("note:header", [None])[0]
    if header:
        header.left, header.top, header.width = emu(40), emu(22), emu(700)
    sub = shapes.get("note:sub", [None])[0]
    if sub:
        sub.left, sub.top, sub.width = emu(40), emu(54), emu(900)

    ui_keys = order_keys("color:", "note:var-")
    for i, key in enumerate(ui_keys):
        col, row = i % 4, i // 4
        x, y = 40 + col * 168, 130 + row * 74
        sw = shapes[f"color:{key}"][0]
        sw.left, sw.top = emu(x), emu(y)
        lbl = shapes.get(f"note:var-{key}", [None])[0]
        if lbl:
            lbl.left, lbl.top = emu(x + 52), emu(y - 2)
    add_text(s, 40, 102, 400, 20, [("UI theme (styles.css)", 12, True, INK)], name="note:ui-vars2")

    pk_keys = order_keys("petcolor:", "note:pk-")
    for i, key in enumerate(pk_keys):
        col, row = i % 6, i // 6
        x, y = 760 + col * 138, 130 + row * 66
        sw = shapes[f"petcolor:{key}"][0]
        sw.left, sw.top = emu(x), emu(y)
        lbl = shapes.get(f"note:pk-{key}", [None])[0]
        if lbl:
            lbl.left, lbl.top = emu(x + 42), emu(y - 4)
    add_text(s, 760, 102, 500, 20, [("Pet pixel palette (js/ui/sprites.js)", 12, True, INK)], name="note:pet-pal2")
    # stale sub-header positions from the portrait layout
    for nm in ("note:ui-vars", "note:pet-pal"):
        for sp in shapes.get(nm, []):
            remove_shape(sp)

    # ---- LIB-PETS: dimension table ---------------------------------------
    s = slide_named(prs, "LIB-PETS")
    shapes = by_name(s)
    pets = {k: shapes[f"pet:{k}"][0] for k in STAGE_DIMS if f"pet:{k}" in shapes}
    header = shapes.get("note:header", [None])[0]
    if header:
        header.left, header.top, header.width = emu(40), emu(22), emu(700)
    sub = shapes.get("note:sub", [None])[0]
    if sub:
        sub.left, sub.top, sub.width = emu(40), emu(54), emu(1100)
        tf = sub.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = ("One ¾ view per stage — the game mirrors it to walk left and derives the back view. "
                  "Each cell is the stage's maximum footprint on the stage (drawn at 2×): a replacement "
                  "sprite must fit inside its cell. Replace a picture → Claude redraws the pixel art.")
        r.font.size = Pt(10.5)
        r.font.name = "Arial"
        r.font.color.rgb = hexc(INK_SOFT)
    # drop old per-stage labels
    for nm in list(shapes):
        if nm.startswith("note:pet-"):
            for sp in shapes[nm]:
                remove_shape(sp)

    stages = ["egg", "baby", "teen", "adult"]
    col_pad, row_pad = 28, 20
    col_w = [round(STAGE_DIMS[k]["stage"][0] * TABLE_SCALE + col_pad) for k in stages]
    body_h = round(max(STAGE_DIMS[k]["stage"][1] for k in stages) * TABLE_SCALE + row_pad)
    tx, ty = 60, 150
    gf = s.shapes.add_table(3, 4, emu(tx), emu(ty), emu(sum(col_w)), emu(36 + body_h + 44))
    gf.name = "note:pet-table"
    tbl = gf.table
    tbl.first_row = False
    tbl.horz_banding = False
    for i, wpt in enumerate(col_w):
        tbl.columns[i].width = emu(wpt)
    tbl.rows[0].height = emu(36)
    tbl.rows[1].height = emu(body_h)
    tbl.rows[2].height = emu(44)
    titles = {"egg": "Egg · Lv 0", "baby": "Baby · Lv 1+", "teen": "Teen · Lv 5+", "adult": "Adult · Lv 10"}
    for i, k in enumerate(stages):
        set_cell(tbl.cell(0, i), [(titles[k], 12, True, INK)], fill="EAFAF0")
        set_cell(tbl.cell(1, i), [("", 8, False, INK)], fill="FFFFFF")
        g, st = STAGE_DIMS[k]["grid"], STAGE_DIMS[k]["stage"]
        set_cell(tbl.cell(2, i), [(f"{g[0]}×{g[1]} px grid", 9.5, True, INK),
                                  (f"≈ {st[0]:.0f}×{st[1]:.0f} px on stage", 8.5, False, INK_SOFT)], fill="FBFAF5")
    # thin neutral borders on every cell
    tc_ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for rr in range(3):
        for cc in range(4):
            tcPr = tbl.cell(rr, cc)._tc.get_or_add_tcPr()
            for tag in ("lnL", "lnR", "lnT", "lnB"):
                ln = tcPr.makeelement(f"{tc_ns}{tag}", {"w": "12700", "cap": "flat"})
                fill = ln.makeelement(f"{tc_ns}solidFill", {})
                clr = ln.makeelement(f"{tc_ns}srgbClr", {"val": LINE})
                fill.append(clr)
                ln.append(fill)
                tcPr.append(ln)
    # place each sprite inside its body cell (bottom-centred, fits the bound)
    x_cursor = tx
    for i, k in enumerate(stages):
        cell_x, cell_w = x_cursor, col_w[i]
        x_cursor += cell_w
        cell_y, cell_h = ty + 36, body_h
        bw = STAGE_DIMS[k]["stage"][0] * TABLE_SCALE
        bh = STAGE_DIMS[k]["stage"][1] * TABLE_SCALE
        pic = pets.get(k)
        if not pic:
            continue
        with Image.open(os.path.join(ASSETS, f"pet-{k}.png")) as im:
            ar = im.width / im.height
        w = min(bw, bh * ar)
        h = w / ar
        px = cell_x + (cell_w - w) / 2
        py = cell_y + cell_h - row_pad / 2 - h
        pic.left, pic.top, pic.width, pic.height = emu(px), emu(py), emu(w), emu(h)

    # ---- LIB-ACCESSORIES relayout ----------------------------------------
    s = slide_named(prs, "LIB-ACCESSORIES")
    shapes = by_name(s)
    header = shapes.get("note:header", [None])[0]
    if header:
        header.left, header.top, header.width = emu(40), emu(22), emu(700)
    sub = shapes.get("note:sub", [None])[0]
    if sub:
        sub.left, sub.top, sub.width = emu(40), emu(54), emu(1100)
        tf = sub.text_frame
        tf.clear()
        r = tf.paragraphs[0].add_run()
        r.text = ("Worn at the slot shown in each caption. Replace a picture → Claude redraws the pixel art. "
                  "Preview outfits in the game's Collection tab — it renders them anchored correctly on the pet.")
        r.font.size = Pt(10.5)
        r.font.name = "Arial"
        r.font.color.rgb = hexc(INK_SOFT)
    accs = sorted({nm.split(":", 1)[1] for nm in shapes if nm.startswith("acc:")},
                  key=lambda k: (shapes[f"acc:{k}"][0].top, shapes[f"acc:{k}"][0].left))
    for i, acc in enumerate(accs):
        col, row = i % 8, i // 8
        cx, cy = 40 + col * 192, 140 + row * 300
        cell = shapes.get(f"note:acc-cell-{acc}", [None])[0]
        img = shapes[f"acc:{acc}"][0]
        lbl = shapes.get(f"note:acc-{acc}", [None])[0]
        if cell:
            cell.left, cell.top, cell.width, cell.height = emu(cx), emu(cy), emu(160), emu(250)
        iw, ih = img.width / 12700, img.height / 12700
        scale = min(110.0 / iw, 130.0 / ih, 1.9)
        img.width, img.height = emu(iw * scale), emu(ih * scale)
        img.left = emu(cx + (160 - iw * scale) / 2)
        img.top = emu(cy + 14 + (130 - ih * scale) / 2)
        if lbl:
            lbl.left, lbl.top, lbl.width = emu(cx + 4), emu(cy + 158), emu(152)

    # ---- Scene slides: split into sky + belt ------------------------------
    for key, item_id in SCENES:
        s = slide_named(prs, f"LIB-SCENE-{key.upper()}")
        shapes = by_name(s)
        for nm in (f"scene:{item_id}", "note:scene-label", "note:offslide-title"):
            for sp in shapes.get(nm, []):
                remove_shape(sp)
        sx = 200
        sky_p = s.shapes.add_picture(os.path.join(ASSETS, f"scene-{key}-sky.png"),
                                     emu(sx), emu(20), emu(STAGE_W), emu(SKY_DISP_H))
        sky_p.name = f"scene:{item_id}.sky"
        belt_p = s.shapes.add_picture(os.path.join(ASSETS, f"scene-{key}-belt.png"),
                                      emu(sx), emu(20 + SKY_DISP_H + 16), emu(STAGE_W), emu(BELT_DISP_H))
        belt_p.name = f"scene:{item_id}.belt"
        add_text(s, 40, 20, 140, 30, [(key.upper(), 18, True, INK)], name="note:scene-title")
        add_text(s, 640, 40, 560, 240, [
            ("SKY — static backdrop", 13, True, "3D6FB4"),
            ("The upper image never moves. Skies, hills, sea, planets live here.", 10.5, False, INK),
            ("", 7, False, INK),
            ("BELT — the pet's roam arena", 13, True, "2C7A4B"),
            ("The lower image is the floor the pet walks on (drawn far-to-near).", 10.5, False, INK),
            ("Flowers, shells, rocks are baked into this image.", 10.5, False, INK),
            ("", 7, False, INK),
            ("Replace either picture (or draw on it) and Claude repaints the", 10.5, False, INK_SOFT),
            ("game's scene painter to match. The pet itself is never part of", 10.5, False, INK_SOFT),
            ("the scene — it is drawn live by the game.", 10.5, False, INK_SOFT),
        ], name="note:scene-guide")

    prs.save(PPTX)
    print("pass 1 saved:", PPTX)


# --------------------------------------------------------------------------
# PASS 2 — zip surgery: "Game stage" slide layout + repoint LAYOUT slides
# --------------------------------------------------------------------------

SP_TEMPLATE = (
    '<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
    '<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
    '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{fill}{line}</p:spPr>'
    '<p:txBody><a:bodyPr/><a:lstStyle/><a:p>{run}</a:p></p:txBody></p:sp>'
)


def sp_xml(sid, name, x, y, w, h, fill=None, line=None, line_w=2, text=None, tsize=9, tcolor="7A748A"):
    f = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
    ln = (f'<a:ln w="{int(line_w * 12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>'
          if line else "<a:ln><a:noFill/></a:ln>")
    run = ""
    if text:
        run = (f'<a:pPr algn="ctr"/><a:r><a:rPr lang="en-US" sz="{int(tsize * 100)}" b="0">'
               f'<a:solidFill><a:srgbClr val="{tcolor}"/></a:solidFill>'
               f'<a:latin typeface="Arial"/></a:rPr><a:t>{text}</a:t></a:r>')
    e = 12700
    return SP_TEMPLATE.format(sid=sid, name=name, x=round(x * e), y=round(y * e),
                              cx=round(w * e), cy=round(h * e), fill=f, line=ln, run=run)


def pass2():
    with zipfile.ZipFile(PPTX) as z:
        entries = {n: z.read(n) for n in z.namelist()}

    # which slides are LAYOUT-*
    layout_slides = []
    for n in list(entries):
        m = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", n)
        if m:
            xml = entries[n].decode("utf-8")
            nm = re.search(r'<p:cSld name="([^"]+)"', xml)
            if nm and nm.group(1).startswith("LAYOUT-"):
                layout_slides.append(n)
    print("layout slides:", len(layout_slides))

    # source layout to clone: whatever LAYOUT-HOME currently uses
    rels_path = layout_slides[0].replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
    src_layout = re.search(r'Target="\.\./slideLayouts/(slideLayout\d+\.xml)"',
                           entries[rels_path].decode()).group(1)
    new_num = 1 + max(int(m.group(1)) for n in entries
                      if (m := re.fullmatch(r"ppt/slideLayouts/slideLayout(\d+)\.xml", n)))
    new_layout = f"slideLayout{new_num}.xml"

    lx = entries[f"ppt/slideLayouts/{src_layout}"].decode("utf-8")
    lx = re.sub(r'(<p:cSld)( name="[^"]*")?', r'\1 name="Game stage"', lx, count=1)
    frame_shapes = "".join([
        sp_xml(9001, "note:tmpl-margin-left", 0, 0, ORIGIN_X, PAGE_H, fill=MARGIN_TINT),
        sp_xml(9002, "note:tmpl-margin-right", ORIGIN_X + STAGE_W, 0, PAGE_W - ORIGIN_X - STAGE_W, PAGE_H, fill=MARGIN_TINT),
        sp_xml(9003, "note:tmpl-margin-top", ORIGIN_X, 0, STAGE_W, ORIGIN_Y, fill=MARGIN_TINT),
        sp_xml(9004, "note:tmpl-margin-bottom", ORIGIN_X, ORIGIN_Y + STAGE_H, STAGE_W, PAGE_H - ORIGIN_Y - STAGE_H, fill=MARGIN_TINT),
        sp_xml(9005, "note:tmpl-stage-frame", ORIGIN_X - 3, ORIGIN_Y - 3, STAGE_W + 6, STAGE_H + 6, line="3B3648", line_w=2.5),
        sp_xml(9006, "note:tmpl-stage-caption", ORIGIN_X, 4, STAGE_W, 20,
               text="GAME STAGE · 390 × 844 · 1 pt = 1 game px", tsize=9.5),
    ])
    lx = lx.replace("</p:spTree>", frame_shapes + "</p:spTree>")
    entries[f"ppt/slideLayouts/{new_layout}"] = lx.encode("utf-8")
    entries[f"ppt/slideLayouts/_rels/{new_layout}.rels"] = entries[f"ppt/slideLayouts/_rels/{src_layout}.rels"]

    # content types
    ct = entries["[Content_Types].xml"].decode("utf-8")
    ov = (f'<Override PartName="/ppt/slideLayouts/{new_layout}" '
          'ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>')
    entries["[Content_Types].xml"] = ct.replace("</Types>", ov + "</Types>").encode("utf-8")

    # register on the master
    master = entries["ppt/slideMasters/slideMaster1.xml"].decode("utf-8")
    ids = [int(i) for i in re.findall(r'<p:sldLayoutId id="(\d+)"', master)]
    mrels = entries["ppt/slideMasters/_rels/slideMaster1.xml.rels"].decode("utf-8")
    rids = [int(i) for i in re.findall(r'Id="rId(\d+)"', mrels)]
    new_id, new_rid = max(ids) + 1, f"rId{max(rids) + 1}"
    master = master.replace("</p:sldLayoutIdLst>",
                            f'<p:sldLayoutId id="{new_id}" r:id="{new_rid}"/></p:sldLayoutIdLst>')
    entries["ppt/slideMasters/slideMaster1.xml"] = master.encode("utf-8")
    mrels = mrels.replace("</Relationships>",
                          f'<Relationship Id="{new_rid}" '
                          'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" '
                          f'Target="../slideLayouts/{new_layout}"/></Relationships>')
    entries["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = mrels.encode("utf-8")

    # repoint every LAYOUT slide
    for sl in layout_slides:
        rp = sl.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
        rx = entries[rp].decode("utf-8").replace(f"slideLayouts/{src_layout}", f"slideLayouts/{new_layout}")
        entries[rp] = rx.encode("utf-8")

    with zipfile.ZipFile(PPTX, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in entries.items():
            z.writestr(n, data)
    print(f"pass 2: layout '{new_layout}' (Game stage) applied to {len(layout_slides)} slides")


# --------------------------------------------------------------------------
# PASS 3 — manifest surgery (bindings for renamed/new shapes; stage block)
# --------------------------------------------------------------------------

def pass3():
    with open(MANIFEST) as f:
        man = json.load(f)
    man["convention"] = ("canvas 1600x900 (16:9); LAYOUT-* slides carry a centred 390x844 stage frame at "
                         "(605, 28) — inside it 1 pt = 1 game px and the extractor reports stage-relative "
                         "coordinates; shape names are sync keys")
    man["stage"] = {"origin": [ORIGIN_X, ORIGIN_Y], "size": [STAGE_W, STAGE_H], "slidePrefix": "LAYOUT-"}
    shapes = man["shapes"]
    for name in [n for n in shapes if n.startswith("prop:") or n.startswith("scene:")]:
        del shapes[name]
    for key, item_id in SCENES:
        shapes[f"scene:{item_id}.sky"] = {
            "slide": f"LIB-SCENE-{key.upper()}",
            "binds": {"file": "js/ui/petview.js", "theme": item_id, "painters": ["drawBackdrop"]},
            "sync": "replace/annotate picture → Claude repaints the static backdrop to match"}
        shapes[f"scene:{item_id}.belt"] = {
            "slide": f"LIB-SCENE-{key.upper()}",
            "binds": {"file": "js/ui/petview.js", "theme": item_id,
                      "painters": ["drawFloor", "FLOOR", "PROPS", "drawProp"]},
            "sync": ("replace/annotate picture → Claude repaints the floor and baked-in props to match; "
                     "the pet is runtime-drawn, never part of this image")}
    for k, d in STAGE_DIMS.items():
        entry = shapes.get(f"pet:{k}")
        if entry is not None:
            entry["bounds"] = {"w": round(d["stage"][0] * TABLE_SCALE, 1),
                               "h": round(d["stage"][1] * TABLE_SCALE, 1),
                               "note": f"LIB-PETS cell at {TABLE_SCALE}x; sprite must fit inside"}
    with open(MANIFEST, "w") as f:
        json.dump(man, f, indent=1, ensure_ascii=False)
    print("pass 3: manifest updated")


if __name__ == "__main__":
    backup = os.path.join(os.environ.get("TMPDIR", "/tmp"), "MASTER-DESIGN.pre-widescreen.pptx")
    shutil.copy2(PPTX, backup)
    print("backup:", backup)
    pass1()
    pass2()
    pass3()
