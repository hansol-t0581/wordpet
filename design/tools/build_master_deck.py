# One-time generator for MASTER-DESIGN.pptx — the editable design document for
# WordPet's graphics and UI (see design/PROTOCOL.md).
#
# It builds the deck from:
#   design/assets/*.png       art exported from the live game
#   design/measure/*.json     element geometry measured from the live DOM
# and writes design/manifest.json (shape name -> code binding + baseline) so
# later syncs can diff the deck against what it looked like when last applied.
#
# IMPORTANT: this script is for the INITIAL build (or a deliberate full rebuild,
# which throws away the teacher's hand edits). Routine updates must edit the
# existing deck in place with python-pptx — see the protocol doc.
#
# Convention: 1 PowerPoint point == 1 CSS pixel at the game's 390x844 design
# viewport. The slide is exactly one phone screen.

import json
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # design/
PROJECT = os.path.dirname(ROOT)
ASSETS = os.path.join(ROOT, "assets")
MEASURE = os.path.join(ROOT, "measure")
OUT_PPTX = os.path.join(PROJECT, "MASTER-DESIGN.pptx")
OUT_MANIFEST = os.path.join(ROOT, "manifest.json")

PAGE_W, PAGE_H = 390, 844  # CSS px == pt

INK = "3B3648"
INK_SOFT = "7A748A"
LINE = "E3E0D8"
CARD = "FFFFFF"

# CSS custom properties (styles.css :root) shown on the TOKENS slide.
CSS_VARS = [
    ("bg", "#f2f7ee", "app background"),
    ("card", "#ffffff", "cards"),
    ("ink", "#3b3648", "main text"),
    ("ink-soft", "#7a748a", "muted text"),
    ("line", "#e3e0d8", "borders"),
    ("mint", "#8fd9a8", "primary buttons"),
    ("mint-dark", "#5cb87f", "primary accents"),
    ("sky", "#aee3f5", "sky / theme color"),
    ("sun", "#f7d154", "coins, highlights"),
    ("coral", "#f2777a", "badges, gacha body"),
    ("pink", "#f7a8b8", "cheeks, hearts"),
    ("blue", "#5d9be8", "links, rare items"),
]

# Pixel-art palette (js/ui/sprites.js PALETTE).
PET_PALETTE = [
    ("K", "#3b3648", "outline"), ("m", "#d8f7e4", "crown light"),
    ("H", "#aee8c2", "highlight"), ("G", "#8fd9a8", "body main"),
    ("g", "#6fbf8c", "body shade"), ("d", "#4f9e72", "deep shade"),
    ("W", "#fdfdf6", "egg white"), ("w", "#e8e4d8", "egg shade"),
    ("v", "#d3cec0", "egg deep"), ("L", "#5cb85c", "leaf"),
    ("l", "#7ed07e", "leaf light"), ("P", "#f7a8b8", "pink"),
    ("p", "#e98ca0", "pink shade"), ("R", "#e85d5d", "red"),
    ("r", "#c74848", "red shade"), ("Y", "#f7d154", "gold"),
    ("y", "#e0b73e", "gold shade"), ("B", "#5d9be8", "blue"),
    ("b", "#4a7fc4", "blue shade"), ("O", "#f0a35e", "straw"),
    ("o", "#d18944", "straw shade"), ("N", "#8a6d4f", "brown"),
    ("D", "#2a2633", "dark"), ("S", "#c9c2b8", "silver"),
]

ACCESSORIES = [
    ("hat", "head", "milestone"), ("crown", "head", "milestone"),
    ("ribbon", "head", "gacha·common"), ("strawhat", "head", "gacha·rare"),
    ("flower", "head", "gacha·common"), ("glasses", "face", "milestone"),
    ("sunglasses", "face", "gacha·rare"), ("scarf", "neck", "milestone"),
    ("nametag", "neck", "milestone"), ("bowtie", "neck", "gacha·common"),
    ("goldmedal", "neck", "milestone"), ("backpack", "body", "milestone"),
    ("cape", "body", "gacha·epic"), ("pencil", "held", "milestone"),
    ("clover", "held", "gacha·common"), ("balloon", "held", "gacha·rare"),
]

PROPS = [
    ("flower-yellow", "meadow"), ("flower-white", "meadow"),
    ("flower-pink", "meadow"), ("flower-sakura", "sakura"),
    ("grass", "meadow"), ("petal-pile", "sakura"), ("shell", "beach"),
    ("starfish", "beach"), ("rock", "space"), ("crystal", "space"),
]

SCENES = [
    ("meadow", "bg-meadow", "default — always available"),
    ("beach", "bg-beach", "gacha · rare"),
    ("sakura", "bg-sakura", "gacha · epic"),
    ("space", "bg-space", "gacha · epic"),
]

manifest = {"convention": "1 slide point = 1 CSS px at 390x844; shape names are sync keys",
            "pptx": "MASTER-DESIGN.pptx", "shapes": {}}


def emu(v):
    return Emu(round(v * 12700))


def parse_color(css):
    """rgb()/rgba() -> (RGBColor, alpha) or (None, 0) if transparent."""
    m = re.match(r"rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)", css or "")
    if not m:
        return None, 0.0
    r, g, b = (int(float(m.group(i))) for i in (1, 2, 3))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    if a == 0:
        return None, 0.0
    if a < 1:  # blend toward white: decks have no per-shape alpha worth fighting for
        r = round(r * a + 255 * (1 - a))
        g = round(g * a + 255 * (1 - a))
        b = round(b * a + 255 * (1 - a))
    return RGBColor(r, g, b), a


def hex_color(s):
    return RGBColor.from_string(s.lstrip("#").upper())


def load_measure(name):
    with open(os.path.join(MEASURE, name)) as f:
        data = json.load(f)
    els = {}
    for el in data["elements"]:
        if "missing" in el:
            continue
        els[el["name"]] = el
    return els


def norm_y(el, keep=("nav",)):
    """Undo the paused screen-in animation offset (+6px) on screen content."""
    if any(el["name"].startswith(k) for k in keep):
        return el["y"]
    return el["y"] - 6


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = emu(PAGE_W)
        self.prs.slide_height = emu(PAGE_H)
        self.blank = self.prs.slide_layouts[6]

    def slide(self, name, bg="F2F7EE"):
        s = self.prs.slides.add_slide(self.blank)
        s._element.cSld.set("name", name)
        if bg:
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = hex_color(bg)
        return s

    # ---- shape helpers -------------------------------------------------

    def register(self, shape, name, slide_name, binds=None, sync=None, el=None):
        shape.name = name
        if name.split(":")[0] in ("note", "ref"):
            return shape
        entry = {"slide": slide_name,
                 "baseline": {"x": round(shape.left / 12700, 1), "y": round(shape.top / 12700, 1),
                              "w": round(shape.width / 12700, 1), "h": round(shape.height / 12700, 1)}}
        if binds:
            entry["binds"] = binds
        if sync:
            entry["sync"] = sync
        if el is not None:
            entry["baseline"]["text"] = (el.get("text") or "")[:70]
        try:
            entry["baseline"]["fill"] = "%06X" % shape.fill.fore_color.rgb
        except Exception:
            pass
        manifest["shapes"][name] = entry
        return shape

    def box(self, s, x, y, w, h, *, fill=None, line=None, lw=2, radius=None,
            shape_type=None):
        st = shape_type or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
        sp = s.shapes.add_shape(st, emu(x), emu(y), emu(w), emu(h))
        if radius is not None and st == MSO_SHAPE.ROUNDED_RECTANGLE:
            try:
                sp.adjustments[0] = max(0.0, min(0.5, radius / max(1.0, min(w, h))))
            except Exception:
                pass
        if fill is None:
            sp.fill.background()
        else:
            sp.fill.solid()
            sp.fill.fore_color.rgb = fill if isinstance(fill, RGBColor) else hex_color(fill)
        if line is None:
            sp.line.fill.background()
        else:
            sp.line.color.rgb = line if isinstance(line, RGBColor) else hex_color(line)
            sp.line.width = Pt(lw)
        sp.shadow.inherit = False
        return sp

    def set_text(self, sp, lines, *, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
        """lines: list of (text, size, bold, color) tuples -> one paragraph each."""
        tf = sp.text_frame
        tf.word_wrap = True
        for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
            setattr(tf, m, Emu(12700))
        tf.vertical_anchor = anchor
        for i, (text, size, bold, color) in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            run = p.add_run()
            run.text = text
            f = run.font
            f.size = Pt(size)
            f.bold = bold
            f.name = "Arial"
            f.color.rgb = color if isinstance(color, RGBColor) else hex_color(color)
        return sp

    def text(self, s, x, y, w, h, lines, *, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
        tb = s.shapes.add_textbox(emu(x), emu(y), emu(w), emu(h))
        self.set_text(tb, lines, align=align, anchor=anchor)
        return tb

    def pic(self, s, fname, x, y, w=None, h=None):
        path = os.path.join(ASSETS, fname)
        kw = {}
        if w is not None:
            kw["width"] = emu(w)
        if h is not None:
            kw["height"] = emu(h)
        return s.shapes.add_picture(path, emu(x), emu(y), **kw)

    def header(self, s, title, sub=None):
        self.text(s, 16, 14, PAGE_W - 32, 30, [(title, 19, True, INK)]).name = "note:header"
        if sub:
            self.text(s, 16, 44, PAGE_W - 32, 40, [(sub, 10.5, False, INK_SOFT)]).name = "note:sub"

    def offslide_note(self, s, title):
        tb = self.text(s, 0, -34, PAGE_W, 28, [(title, 14, True, "B04A4A")], align=PP_ALIGN.CENTER)
        tb.name = "note:offslide-title"


def measured_box(deck, s, slide_name, el, name, *, binds=None, sync=None,
                 text_lines=None, radius=None, fill=None, line=None, lw=None):
    """Create a shape straight from a DOM measurement."""
    f = fill if fill is not None else parse_color(el.get("bg"))[0]
    ln = line
    if ln is None:
        bw = float((el.get("bw") or "0px").split("px")[0].split()[0] or 0)
        ln = parse_color(el.get("border"))[0] if bw > 0 else None
    r = radius
    if r is None:
        rad = (el.get("radius") or "0px").split("px")[0]
        r = min(float(rad or 0), min(el["w"], el["h"]) / 2)
    sp = deck.box(s, el["x"], norm_y(el), el["w"], el["h"], fill=f, line=ln,
                  lw=lw if lw is not None else 2, radius=r if r > 0 else None)
    if text_lines:
        deck.set_text(sp, text_lines)
    deck.register(sp, name, slide_name, binds=binds, sync=sync, el=el)
    return sp


def px_size(fname):
    from PIL import Image
    with Image.open(os.path.join(ASSETS, fname)) as im:
        return im.size


def main():
    deck = Deck()

    # ================= 1. README =================
    s = deck.slide("README", bg="FFFFFF")
    deck.text(s, 20, 22, PAGE_W - 40, 60,
              [("WordPet — Master Design", 24, True, INK),
               ("This file drives the game's graphics & UI.", 12, False, INK_SOFT)])
    body = [
        ("HOW TO USE", 13, True, "2C7A4B"),
        ("1. Edit shapes on any slide: move, resize, recolor, retype text, or replace a picture.", 10.5, False, INK),
        ("2. Save this file (keep the name and location).", 10.5, False, INK),
        ("3. Tell Claude:  “sync the master design” — the game code is updated to match.", 10.5, False, INK),
        ("", 6, False, INK),
        ("SHAPE NAMES ARE THE LINK TO THE CODE", 13, True, "2C7A4B"),
        ("Every element has a name — see Home → Arrange → Selection Pane.", 10.5, False, INK),
        ("Don't rename or delete named shapes. New shapes you add: give them a clear name in the", 10.5, False, INK),
        ("Selection Pane (or leave it — Claude will ask / name it on sync).", 10.5, False, INK),
        ("", 6, False, INK),
        ("NAME PREFIXES", 13, True, "2C7A4B"),
        ("color:* / petcolor:*   theme colors (recolor a swatch to re-theme game or pet)", 10.5, False, INK),
        ("pet:* acc:* prop:*     game art (replace picture → Claude re-draws pixel art to match)", 10.5, False, INK),
        ("scene:*                full backgrounds (reference exports of the painted scenes)", 10.5, False, INK),
        ("home:* review:* collection:* gacha:* settings:* fx:*   layout mirrors, one slide per tab", 10.5, False, INK),
        ("note:* / ref:*         labels & helpers — ignored by sync, safe to move", 10.5, False, INK),
        ("", 6, False, INK),
        ("LAYOUT SLIDES = ONE PHONE SCREEN", 13, True, "2C7A4B"),
        ("Slide canvas is exactly the game screen (390×844). 1 PowerPoint point = 1 game pixel.", 10.5, False, INK),
        ("Moving/resizing a shape moves that element in the game on the next sync.", 10.5, False, INK),
        ("", 6, False, INK),
        ("ADDING FEATURES", 13, True, "2C7A4B"),
        ("Ask Claude for a new feature in chat — Claude builds it AND adds its graphics", 10.5, False, INK),
        ("to this file (new slides as needed). This file never has to be rebuilt from scratch.", 10.5, False, INK),
    ]
    deck.text(s, 20, 96, PAGE_W - 40, PAGE_H - 130, body)
    for sp in s.shapes:
        if not sp.name.startswith("note:"):
            sp.name = "note:readme"

    # ================= 2. TOKENS =================
    s = deck.slide("TOKENS")
    deck.header(s, "\U0001F3A8 Theme colors", "Recolor a swatch → sync updates the game stylesheet / pet palette.")
    y = 92
    deck.text(s, 16, y - 22, 200, 18, [("UI theme (styles.css)", 11, True, INK)]).name = "note:ui-vars"
    for i, (var, hexv, label) in enumerate(CSS_VARS):
        col, row = i % 3, i // 3
        x, yy = 16 + col * 122, y + row * 62
        sw = deck.box(s, x, yy, 46, 34, fill=hexv.lstrip("#"), line=LINE, radius=8)
        deck.register(sw, f"color:{var}", "TOKENS",
                      binds={"file": "styles.css", "cssVar": f"--{var}"},
                      sync="fill → CSS variable value")
        deck.text(s, x + 52, yy, 66, 40,
                  [(f"--{var}", 9.5, True, INK), (hexv, 8.5, False, INK_SOFT),
                   (label, 7.5, False, INK_SOFT)]).name = f"note:var-{var}"
    y += 4 * 62 + 18
    deck.text(s, 16, y - 22, 300, 18, [("Pet pixel palette (js/ui/sprites.js)", 11, True, INK)]).name = "note:pet-pal"
    for i, (key, hexv, label) in enumerate(PET_PALETTE):
        col, row = i % 4, i // 4
        x, yy = 16 + col * 92, y + row * 56
        sw = deck.box(s, x, yy, 36, 28, fill=hexv.lstrip("#"), line=LINE, radius=6)
        deck.register(sw, f"petcolor:{key}", "TOKENS",
                      binds={"file": "js/ui/sprites.js", "paletteKey": key},
                      sync="fill → PALETTE entry")
        deck.text(s, x + 40, yy - 2, 50, 34,
                  [(key, 9.5, True, INK), (label, 7.5, False, INK_SOFT)]).name = f"note:pk-{key}"

    # ================= 3. LIB PETS =================
    s = deck.slide("LIB-PETS")
    deck.header(s, "\U0001F423 Pet sprites", "Front & side views per stage (back views derive automatically). "
                "Replace a picture → Claude re-draws the pixel map to match.")
    stages = [("egg", "Egg  · Lv 0"), ("baby", "Baby · Lv 1+"), ("teen", "Teen · Lv 5+"), ("adult", "Adult · Lv 10")]
    row_y = 96
    for stage, label in stages:
        deck.text(s, 16, row_y + 40, 92, 60,
                  [(label, 11, True, INK), ("scale x4", 8, False, INK_SOFT)]).name = f"note:pet-{stage}"
        x = 118
        for view in ("front", "side"):
            fname = f"pet-{stage}-{view}.png"
            w, h = px_size(fname)
            disp_h = 118.0
            disp_w = w * disp_h / h
            p = deck.pic(s, fname, x, row_y + (128 - disp_h), disp_w, disp_h)
            deck.register(p, f"pet:{stage}.{view}", "LIB-PETS",
                          binds={"file": "js/ui/sprites.js", "map": f"STAGES.{stage}.views.{view}"},
                          sync="picture → pixel map (Claude redraws)")
            deck.text(s, x, row_y + 132, disp_w, 14, [(view, 8, False, INK_SOFT)],
                      align=PP_ALIGN.CENTER).name = f"note:pet-{stage}-{view}"
            x += disp_w + 34
        row_y += 168

    # ================= 4. LIB ACCESSORIES =================
    s = deck.slide("LIB-ACCESSORIES")
    deck.header(s, "\U0001F452 Accessories", "Worn at the slot in the caption. Replace a picture → pixel map redrawn; "
                "drag one onto a pet on LIB-PETS to preview (visual only).")
    for i, (acc, slot, src) in enumerate(ACCESSORIES):
        col, row = i % 4, i // 4
        cx, cy = 16 + col * 92, 96 + row * 128
        cell = deck.box(s, cx, cy, 84, 118, fill="FBFAF5", line=LINE, radius=12)
        cell.name = f"note:acc-cell-{acc}"
        w, h = px_size(f"acc-{acc}.png")
        disp_w = min(56.0, 84.0 * w / max(w, h))
        disp_h = h * disp_w / w
        if disp_h > 56:
            disp_h, disp_w = 56.0, w * 56.0 / h
        p = deck.pic(s, f"acc-{acc}.png", cx + (84 - disp_w) / 2, cy + 8 + (56 - disp_h) / 2, disp_w, disp_h)
        deck.register(p, f"acc:{acc}", "LIB-ACCESSORIES",
                      binds={"file": "js/ui/sprites.js", "map": f"ACCESSORIES.{acc}"},
                      sync="picture → pixel map (Claude redraws)")
        deck.text(s, cx + 2, cy + 70, 80, 44,
                  [(acc, 9.5, True, INK), (slot, 8, False, "2C7A4B"), (src, 7.5, False, INK_SOFT)],
                  align=PP_ALIGN.CENTER).name = f"note:acc-{acc}"

    # ================= 5. LIB PROPS =================
    s = deck.slide("LIB-PROPS")
    deck.header(s, "\U0001F33C Scene props", "Decorations scattered on the floor belt. Their positions per scene "
                "are on the scene slides; sizes here are display-only.")
    for i, (prop, theme) in enumerate(PROPS):
        col, row = i % 3, i // 3
        cx, cy = 16 + col * 122, 96 + row * 172
        cell = deck.box(s, cx, cy, 112, 158, fill="FFFFFF", line=LINE, radius=12)
        cell.name = f"note:prop-cell-{prop}"
        p = deck.pic(s, f"prop-{prop}.png", cx + 21, cy + 10, 70, 75)
        deck.register(p, f"prop:{prop}", "LIB-PROPS",
                      binds={"file": "js/ui/petview.js", "drawFn": "drawProp", "type": prop},
                      sync="picture → draw code (Claude redraws)")
        deck.text(s, cx + 4, cy + 96, 104, 50,
                  [(prop, 9.5, True, INK), (f"used in: {theme}", 8, False, INK_SOFT)],
                  align=PP_ALIGN.CENTER).name = f"note:prop-{prop}"

    # ================= 6-9. SCENES =================
    for key, item_id, avail in SCENES:
        s = deck.slide(f"LIB-SCENE-{key.upper()}", bg="FFFFFF")
        p = deck.pic(s, f"scene-{key}.png", 0, 0, PAGE_W, PAGE_H)
        deck.register(p, f"scene:{item_id}", f"LIB-SCENE-{key.upper()}",
                      binds={"file": "js/ui/petview.js", "theme": item_id,
                             "painters": ["drawBackdrop", "drawFloor", "PROPS", "FLOOR"]},
                      sync="replace/annotate picture → Claude repaints the scene painters to match")
        chip = deck.box(s, 12, 12, 170, 30, fill="FFFFFF", line=INK, radius=15)
        deck.set_text(chip, [(f"{key} — {avail}", 10, True, INK)])
        chip.name = "note:scene-label"
        deck.offslide_note(s, f"SCENE · {key} — exported from the live game (pet shown parked centre)")

    # ================= 10. LAYOUT HOME =================
    s = deck.slide("LAYOUT-HOME", bg="FFFFFF")
    deck.offslide_note(s, "LAYOUT · Home tab — move/resize shapes, then sync")
    home = load_measure("layout-home.json")
    p = deck.pic(s, "scene-meadow.png", 0, 0, PAGE_W, PAGE_H)
    deck.register(p, "home:pet-stage", "LAYOUT-HOME",
                  binds={"file": "js/ui/screens/home.js", "selector": "#pet-canvas"},
                  sync="reference picture (scene painted at runtime; pet wanders)")

    el = home["pet-name"]
    tb = deck.text(s, el["x"], norm_y(el), el["w"] + 30, el["h"], [("Mochi", 19, True, INK)])
    deck.register(tb, "home:pet-name", "LAYOUT-HOME",
                  binds={"file": "styles.css", "selector": ".pet-name"}, sync="position/font", el=el)

    for name, sel, txt in [("level-chip", ".level-chip", "Adult Lv.10"),
                           ("coin-chip", ".coin-chip", "\U0001FA99 87"),
                           ("streak-chip", ".streak-chip", "\U0001F525 6d")]:
        el = home[name]
        fs = float(el["fs"].replace("px", ""))
        measured_box(deck, s, "LAYOUT-HOME", el, f"home:{name}",
                     binds={"file": "styles.css", "selector": f".{name}"},
                     sync="position/size/colors", text_lines=[(txt, fs, True, parse_color(el["color"])[0])])

    el = home["status-card"]
    measured_box(deck, s, "LAYOUT-HOME", el, "home:status-card",
                 binds={"file": "styles.css", "selector": ".home-hud .status-card"}, sync="position/size/colors")
    el = home["meter-label"]
    deck.register(deck.text(s, el["x"], norm_y(el), el["w"] + 10, el["h"], [("Lv 10", 14, True, INK)]),
                  "home:meter-label", "LAYOUT-HOME", binds={"file": "styles.css", "selector": ".meter-label"},
                  sync="position/font", el=el)
    el = home["xp-meter"]
    measured_box(deck, s, "LAYOUT-HOME", el, "home:xp-meter",
                 binds={"file": "styles.css", "selector": ".meter.xp-meter"}, sync="position/size/colors")
    el = home["xp-fill"]
    sp = deck.box(s, el["x"], norm_y(el), el["w"] * 0.72, el["h"], fill="F5BE5A", radius=el["h"] / 2)
    deck.register(sp, "home:xp-fill", "LAYOUT-HOME",
                  binds={"file": "styles.css", "selector": ".xp-fill"}, sync="fill colors (width is runtime XP)")
    el = home["xp-text"]
    deck.register(deck.text(s, el["x"], norm_y(el), el["w"], el["h"], [("MAX", 12, True, INK_SOFT)],
                            align=PP_ALIGN.RIGHT),
                  "home:xp-text", "LAYOUT-HOME", binds={"file": "styles.css", "selector": ".meter-value"},
                  sync="position/font", el=el)

    el = home["fab"]
    fab = measured_box(deck, s, "LAYOUT-HOME", el, "home:study-fab",
                       binds={"file": "styles.css", "selector": ".fab"},
                       sync="position/size/colors", text_lines=[("\U0001F4DA", 26, False, INK)])
    el = home["badge"]
    measured_box(deck, s, "LAYOUT-HOME", el, "home:due-badge",
                 binds={"file": "styles.css", "selector": ".badge"},
                 sync="position/size/colors", text_lines=[("5", 12, True, "FFFFFF")])

    el = home["nav"]
    measured_box(deck, s, "LAYOUT-HOME", el, "home:nav-bar",
                 binds={"file": "styles.css", "selector": "#nav"}, sync="position/size/colors",
                 radius=0, line=hex_color(LINE), lw=2)
    nav_items = [("home", "\U0001F3E0", "Home", True), ("collection", "\U0001F452", "Collection", False),
                 ("gacha", "\U0001F3B0", "Gacha", False), ("settings", "⚙️", "Settings", False)]
    for i, (nid, icon, label, active) in enumerate(nav_items):
        el = home[f"nav-btn[{i}]"]
        col = INK if active else INK_SOFT
        sp = deck.box(s, el["x"], el["y"], el["w"], el["h"],
                      fill="EAFAF0" if active else None, radius=12)
        deck.set_text(sp, [(icon, 17, False, col), (label, 11, True, col)])
        deck.register(sp, f"home:nav-{nid}", "LAYOUT-HOME",
                      binds={"file": "js/ui/app.js", "nav": nid, "css": ".nav-btn"},
                      sync="icon/label text; active tint via color:*", el=el)

    # ================= 11. LAYOUT REVIEW (QUESTION) =================
    s = deck.slide("LAYOUT-REVIEW-QUESTION")
    deck.offslide_note(s, "LAYOUT · Study session — multiple-choice question")
    q = load_measure("layout-review-question.json")
    el = q["quit-btn"]
    measured_box(deck, s, "LAYOUT-REVIEW-QUESTION", el, "review:quit-btn",
                 binds={"file": "styles.css", "selector": ".icon-btn"},
                 sync="position/size/colors", text_lines=[("✕", 14, True, INK_SOFT)])
    el = q["progress-track"]
    measured_box(deck, s, "LAYOUT-REVIEW-QUESTION", el, "review:progress-track",
                 binds={"file": "styles.css", "selector": ".progress-track"}, sync="position/size/colors")
    sp = deck.box(s, el["x"] + 2, norm_y(el) + 2, (el["w"] - 4) * 0.4, el["h"] - 4, fill="7CCB93", radius=(el["h"] - 4) / 2)
    deck.register(sp, "review:progress-fill", "LAYOUT-REVIEW-QUESTION",
                  binds={"file": "styles.css", "selector": ".progress-fill"}, sync="fill colors (width is runtime)")
    el = q["progress-text"]
    deck.register(deck.text(s, el["x"] - 6, norm_y(el), el["w"] + 8, el["h"], [("2/12", 13, True, INK_SOFT)],
                            align=PP_ALIGN.RIGHT),
                  "review:progress-text", "LAYOUT-REVIEW-QUESTION",
                  binds={"file": "styles.css", "selector": ".progress-text"}, sync="font", el=el)
    if "practice-banner" in q:
        el = q["practice-banner"]
        measured_box(deck, s, "LAYOUT-REVIEW-QUESTION", el, "review:practice-banner",
                     binds={"file": "styles.css", "selector": ".practice-banner"},
                     sync="position/size/colors",
                     text_lines=[("✨ Practice round — XP already earned today", 11, True, "8A6D1A")])
    el = q["q-instruction"]
    deck.register(deck.text(s, 20, norm_y(el), PAGE_W - 40, el["h"], [("Choose the right meaning", 13, True, INK_SOFT)],
                            align=PP_ALIGN.CENTER),
                  "review:q-instruction", "LAYOUT-REVIEW-QUESTION",
                  binds={"file": "styles.css", "selector": ".q-instruction"}, sync="font/position", el=el)
    el = q["q-word"]
    deck.register(deck.text(s, 20, norm_y(el), PAGE_W - 40, el["h"] + 6, [("library", 40, True, INK)],
                            align=PP_ALIGN.CENTER),
                  "review:q-word", "LAYOUT-REVIEW-QUESTION",
                  binds={"file": "styles.css", "selector": ".q-word"}, sync="font/position", el=el)
    el = q["q-pos"]
    deck.register(deck.text(s, 20, norm_y(el), PAGE_W - 40, el["h"], [("noun", 12, True, INK_SOFT)],
                            align=PP_ALIGN.CENTER),
                  "review:q-pos", "LAYOUT-REVIEW-QUESTION",
                  binds={"file": "styles.css", "selector": ".q-pos"}, sync="font/position", el=el)
    opts = ["도서관", "학교", "입쁘", "공원"]
    for i in range(4):
        el = q.get(f"option-btn[{i}]")
        if not el:
            continue
        measured_box(deck, s, "LAYOUT-REVIEW-QUESTION", el, f"review:option-{i + 1}",
                     binds={"file": "styles.css", "selector": ".option-btn"},
                     sync="size/colors (grid gap from positions)",
                     text_lines=[(opts[i], 16.5, True, INK)], line=hex_color(INK))

    # ================= 12. LAYOUT REVIEW (NEW WORD) =================
    s = deck.slide("LAYOUT-REVIEW-INTRO")
    deck.offslide_note(s, "LAYOUT · Study session — new word intro card")
    intro = load_measure("layout-review-intro.json")
    for src, name, binds_sel, txt in [
            ("quit-btn", "reviewIntro:quit-btn", ".icon-btn", [("✕", 14, True, INK_SOFT)]),
            ("progress-track", "reviewIntro:progress-track", ".progress-track", None)]:
        el = intro[src]
        measured_box(deck, s, "LAYOUT-REVIEW-INTRO", el, name,
                     binds={"file": "styles.css", "selector": binds_sel}, sync="position/size/colors",
                     text_lines=txt)
    el = intro["intro-card"]
    card = measured_box(deck, s, "LAYOUT-REVIEW-INTRO", el, "reviewIntro:card",
                        binds={"file": "styles.css", "selector": ".intro-card"}, sync="position/size/colors")
    cx, cy, cw = el["x"], norm_y(el), el["w"]
    rows = [("intro-tag", "NEW WORD", 13, True, "A06A10"),
            ("intro-en", "library", 42, True, INK),
            ("intro-pos", "noun", 12, True, INK_SOFT),
            ("intro-kr", "도서관", 24, True, "2C7A4B")]
    for src, txt, size, bold, color in rows:
        el = intro[src]
        deck.register(deck.text(s, cx + 10, norm_y(el), cw - 20, el["h"] + 8, [(txt, size, bold, color)],
                                align=PP_ALIGN.CENTER),
                      f"reviewIntro:{src}", "LAYOUT-REVIEW-INTRO",
                      binds={"file": "styles.css", "selector": f".{src}"}, sync="font", el=el)
    el = intro.get("intro-example")
    if el:
        sp = measured_box(deck, s, "LAYOUT-REVIEW-INTRO", el, "reviewIntro:example",
                          binds={"file": "styles.css", "selector": ".intro-example"},
                          sync="position/size/colors", fill=hex_color("F6F9F2"), radius=12)
        deck.set_text(sp, [("“I read books at the library.”", 12, False, INK),
                           ("나는 도서관에서 책을 읽어요.", 9.5, False, INK_SOFT)])
    el = intro["intro-ok"]
    measured_box(deck, s, "LAYOUT-REVIEW-INTRO", el, "reviewIntro:got-it",
                 binds={"file": "styles.css", "selector": ".btn-primary.btn-big"},
                 sync="size/colors", text_lines=[("Got it!", 17, True, INK)], line=hex_color(INK))

    # ================= 13. LAYOUT REVIEW (SUMMARY) =================
    s = deck.slide("LAYOUT-REVIEW-SUMMARY")
    deck.offslide_note(s, "LAYOUT · Study session — end-of-session payout (composed from CSS)")
    card = deck.box(s, 14, 160, PAGE_W - 28, 330, fill="FFFFFF", line=LINE, radius=16)
    deck.register(card, "reviewDone:card", "LAYOUT-REVIEW-SUMMARY",
                  binds={"file": "styles.css", "selector": ".summary-card"}, sync="position/size/colors")
    deck.register(deck.text(s, 14, 182, PAGE_W - 28, 52, [("\U0001F389", 40, False, INK)], align=PP_ALIGN.CENTER),
                  "reviewDone:emoji", "LAYOUT-REVIEW-SUMMARY",
                  binds={"file": "js/ui/screens/review.js", "slot": "summary emoji"}, sync="text")
    deck.register(deck.text(s, 14, 238, PAGE_W - 28, 30, [("Today's study is done!", 21, True, INK)],
                            align=PP_ALIGN.CENTER),
                  "reviewDone:title", "LAYOUT-REVIEW-SUMMARY",
                  binds={"file": "js/core/i18n.js", "key": "review.doneTitle"}, sync="text/font")
    cells = [("+120", "XP", 30, 282), ("+12", "Coins", 199, 282), ("6 days", "Streak", 30, 344)]
    for i, (num, label, x, y) in enumerate(cells):
        cell = deck.box(s, x, y, 161, 54, fill="F6F9F2", radius=12)
        deck.set_text(cell, [(num, 21, True, "2C7A4B"), (label, 12, True, INK_SOFT)])
        deck.register(cell, f"reviewDone:stat-{label.lower()}", "LAYOUT-REVIEW-SUMMARY",
                      binds={"file": "styles.css", "selector": ".summary-item"}, sync="size/colors")
    deck.register(deck.text(s, 24, 406, PAGE_W - 48, 20,
                            [("9/12 correct on the first try · Mochi is happy!", 13, True, INK_SOFT)],
                            align=PP_ALIGN.CENTER),
                  "reviewDone:sub", "LAYOUT-REVIEW-SUMMARY",
                  binds={"file": "styles.css", "selector": ".summary-sub"}, sync="font")
    btn = deck.box(s, 96, 432, 198, 46, fill="8FD9A8", line=INK, radius=16)
    deck.set_text(btn, [("Home", 17, True, INK)])
    deck.register(btn, "reviewDone:home-btn", "LAYOUT-REVIEW-SUMMARY",
                  binds={"file": "styles.css", "selector": ".btn-primary.btn-big"}, sync="size/colors")

    # ================= 14. LAYOUT COLLECTION =================
    s = deck.slide("LAYOUT-COLLECTION")
    deck.offslide_note(s, "LAYOUT · Collection tab")
    coll = load_measure("layout-collection.json")
    el = coll["title"]
    deck.register(deck.text(s, el["x"], norm_y(el), 260, el["h"], [("\U0001F452 Collection", 20, True, INK)]),
                  "collection:title", "LAYOUT-COLLECTION",
                  binds={"file": "js/core/i18n.js", "key": "collection.title"}, sync="text/font", el=el)
    el = coll["preview-wrap"]
    pw = measured_box(deck, s, "LAYOUT-COLLECTION", el, "collection:pet-preview",
                      binds={"file": "styles.css", "selector": ".pet-preview-wrap"}, sync="position/size")
    pv = deck.pic(s, "scene-meadow.png", el["x"] + 2, norm_y(el) + 2, el["w"] - 4, el["h"] - 4)
    pv.name = "ref:preview-scene"
    pv.crop_bottom = 0.35
    ms_items = [("nametag", "\U0001F3F7️", "Name Tag"), ("scarf", "\U0001F9E3", "Scarf"),
                ("hat", "\U0001F9E2", "Cap"), ("glasses", "\U0001F453", "Glasses"),
                ("crown", "\U0001F451", "Crown"), ("backpack", "\U0001F392", "Backpack"),
                ("goldmedal", "\U0001F947", "Medal"), ("pencil", "✏️", "Pencil")]
    sections = [("milestones", "\U0001F3C5 Milestone rewards", "card[0]"), ]
    el = coll["card[0]"]
    measured_box(deck, s, "LAYOUT-COLLECTION", el, "collection:milestone-card",
                 binds={"file": "styles.css", "selector": ".collection-screen .card"}, sync="position/size/colors")
    el = coll["section-title[0]"]
    deck.register(deck.text(s, el["x"], norm_y(el), el["w"], el["h"] + 4,
                            [("\U0001F3C5 Milestone rewards", 15, True, INK),
                             ("tap an unlocked item to wear it", 9, False, INK_SOFT)]),
                  "collection:milestone-title", "LAYOUT-COLLECTION",
                  binds={"file": "js/core/i18n.js", "key": "collection.milestones"}, sync="text/font", el=el)
    for i, (iid, emoji, label) in enumerate(ms_items):
        el = coll.get(f"ms-cell[{i}]")
        if not el:
            continue
        cell = deck.box(s, el["x"], norm_y(el), el["w"], el["h"], fill="FBFAF5", line=hex_color(LINE), radius=12)
        deck.set_text(cell, [(emoji, 17, False, INK), (label, 8.5, True, INK)])
        deck.register(cell, f"collection:item-{iid}", "LAYOUT-COLLECTION",
                      binds={"file": "js/ui/screens/collection.js", "item": iid, "css": ".item-cell"},
                      sync="cell size/colors apply to all cells; emoji → ITEM_EMOJI", el=el)
    el = coll["card[1]"]
    measured_box(deck, s, "LAYOUT-COLLECTION", el, "collection:gacha-card",
                 binds={"file": "styles.css", "selector": ".collection-screen .card"}, sync="position/size/colors")
    el = coll["section-title[1]"]
    deck.register(deck.text(s, el["x"], norm_y(el), el["w"], el["h"] + 4,
                            [("\U0001F3B0 Capsule items", 15, True, INK),
                             ("from the gacha — mystery until owned", 9, False, INK_SOFT)]),
                  "collection:gacha-title", "LAYOUT-COLLECTION",
                  binds={"file": "js/core/i18n.js", "key": "collection.gachaItems"}, sync="text/font", el=el)
    g0 = coll["g-cell"]
    m0 = coll["ms-cell[0]"]
    pitch_x = coll["ms-cell[1]"]["x"] - m0["x"]
    pitch_y = coll["ms-cell[4]"]["y"] - m0["y"]
    g_items = [("ribbon", "\U0001F380", "Ribbon", "common"), ("bowtie", "\U0001F380", "Bow Tie", "common"),
               ("flower", "\U0001F338", "Flower", "common"), ("clover", "\U0001F340", "Clover", "common"),
               ("strawhat", "\U0001F452", "Straw Hat", "rare"), ("sunglasses", "\U0001F576️", "Sunglasses", "rare"),
               ("balloon", "\U0001F388", "Balloon", "rare"), ("cape", "\U0001F9B8", "Cape", "epic")]
    rarity_line = {"common": LINE, "rare": "8DB8EE", "epic": "C9A0E8"}
    for i, (iid, emoji, label, rarity) in enumerate(g_items):
        x = g0["x"] + (i % 4) * pitch_x
        y = norm_y(g0) + (i // 4) * pitch_y
        cell = deck.box(s, x, y, g0["w"], g0["h"], fill="FBFAF5", line=rarity_line[rarity], radius=12)
        deck.set_text(cell, [(emoji, 17, False, INK), (label, 8.5, True, INK), (rarity, 7.5, False, INK_SOFT)])
        deck.register(cell, f"collection:item-{iid}", "LAYOUT-COLLECTION",
                      binds={"file": "js/ui/screens/collection.js", "item": iid, "css": ".item-cell"},
                      sync="rarity border via rarity-* CSS; emoji → ITEM_EMOJI")
    el = coll["card[2]"]
    measured_box(deck, s, "LAYOUT-COLLECTION", el, "collection:bg-card",
                 binds={"file": "styles.css", "selector": ".collection-screen .card"}, sync="position/size/colors")
    el = coll["section-title[2]"]
    deck.register(deck.text(s, el["x"], norm_y(el), el["w"], el["h"] + 4,
                            [("\U0001F5BC️ Backgrounds", 15, True, INK),
                             ("scene themes for the home stage", 9, False, INK_SOFT)]),
                  "collection:bg-title", "LAYOUT-COLLECTION",
                  binds={"file": "js/core/i18n.js", "key": "collection.backgrounds"}, sync="text/font", el=el)
    bg_items = [("default", "\U0001F33F", "Meadow", "default"), ("bg-beach", "\U0001F3D6️", "Beach", "rare"),
                ("bg-sakura", "\U0001F338", "Sakura", "epic"), ("bg-space", "\U0001F30C", "Space", "epic")]
    for i, (iid, emoji, label, rarity) in enumerate(bg_items):
        el = coll.get(f"bg-cell[{i}]")
        if not el:
            continue
        cell = deck.box(s, el["x"], norm_y(el), el["w"], el["h"], fill="FBFAF5",
                        line=rarity_line.get(rarity, LINE), radius=12)
        deck.set_text(cell, [(emoji, 17, False, INK), (label, 8.5, True, INK), (rarity, 7.5, False, INK_SOFT)])
        deck.register(cell, f"collection:bg-{iid}", "LAYOUT-COLLECTION",
                      binds={"file": "js/ui/screens/collection.js", "item": iid, "css": ".item-cell"},
                      sync="cell styling; scene art on its LIB-SCENE slide", el=el)

    # ================= 15. LAYOUT GACHA =================
    s = deck.slide("LAYOUT-GACHA")
    deck.offslide_note(s, "LAYOUT · Gacha tab")
    ga = load_measure("layout-gacha.json")
    el = ga["title"]
    deck.register(deck.text(s, el["x"], norm_y(el), 240, el["h"], [("\U0001F3B0 Capsule Gacha", 20, True, INK)]),
                  "gacha:title", "LAYOUT-GACHA",
                  binds={"file": "js/core/i18n.js", "key": "gacha.title"}, sync="text/font", el=el)
    el = ga["coin-chip"]
    measured_box(deck, s, "LAYOUT-GACHA", el, "gacha:coin-chip",
                 binds={"file": "styles.css", "selector": ".coin-chip"},
                 sync="position/size/colors", text_lines=[("\U0001FA99 87", 13, True, "8A6D1A")])
    el = ga["machine"]
    measured_box(deck, s, "LAYOUT-GACHA", el, "gacha:machine-card",
                 binds={"file": "styles.css", "selector": ".gacha-machine"}, sync="position/size/colors")
    el = ga["dome"]
    dome = deck.box(s, el["x"], norm_y(el), el["w"], el["h"], fill="DEEFF8", line=INK, lw=3,
                    shape_type=MSO_SHAPE.ROUND_2_SAME_RECTANGLE)
    try:
        dome.adjustments[0] = 0.5
        dome.adjustments[1] = 0.0
    except Exception:
        pass
    deck.set_text(dome, [("\U0001F534 \U0001F7E1 \U0001F535 \U0001F7E2 \U0001F7E3", 15, False, INK)])
    dome.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    deck.register(dome, "gacha:machine-dome", "LAYOUT-GACHA",
                  binds={"file": "styles.css", "selector": ".machine-dome"},
                  sync="size/colors; capsules are text", el=el)
    el = ga["body"]
    body = measured_box(deck, s, "LAYOUT-GACHA", el, "gacha:machine-body",
                        binds={"file": "styles.css", "selector": ".machine-body"},
                        sync="size/colors", radius=10, lw=3, line=hex_color(INK))
    el = ga["slot"]
    measured_box(deck, s, "LAYOUT-GACHA", el, "gacha:machine-slot",
                 binds={"file": "styles.css", "selector": ".machine-slot"}, sync="size/colors", radius=8)
    el = ga["roll-btn"]
    measured_box(deck, s, "LAYOUT-GACHA", el, "gacha:roll-btn",
                 binds={"file": "styles.css", "selector": ".btn-primary.btn-big", "i18n": "gacha.roll"},
                 sync="size/colors/text", text_lines=[("Open a capsule (10 \U0001FA99)", 17, True, INK)],
                 line=hex_color(INK))
    el = ga["note[0]"]
    deck.register(deck.text(s, 20, norm_y(el), PAGE_W - 40, el["h"] + 4,
                            [("Cosmetic items only — your pet grows by studying, never by luck.",
                              10.5, True, INK_SOFT)], align=PP_ALIGN.CENTER),
                  "gacha:note", "LAYOUT-GACHA",
                  binds={"file": "js/core/i18n.js", "key": "gacha.note"}, sync="text/font", el=el)
    el = ga["odds-card"]
    measured_box(deck, s, "LAYOUT-GACHA", el, "gacha:odds-card",
                 binds={"file": "styles.css", "selector": ".odds-card"}, sync="position/size/colors")
    el = ga["odds-title"]
    deck.register(deck.text(s, el["x"], norm_y(el), el["w"], 20,
                            [("\U0001F4CB Odds & items (all public!)", 15, True, INK)]),
                  "gacha:odds-title", "LAYOUT-GACHA",
                  binds={"file": "js/core/i18n.js", "key": "gacha.oddsTitle"}, sync="text/font", el=el)
    odds_rows = [("common", "Common", "60%", "\U0001F380 Ribbon · \U0001F380 Bow Tie · \U0001F338 Flower · \U0001F340 Clover", INK),
                 ("rare", "Rare", "30%", "\U0001F452 Straw Hat · \U0001F576️ Sunglasses · \U0001F388 Balloon · \U0001F3D6️ Beach", "3D6FB4"),
                 ("epic", "Epic", "10%", "\U0001F9B8 Cape · \U0001F338 Sakura · \U0001F30C Space", "8A4BBF")]
    for i, (rid, label, pct, items_txt, color) in enumerate(odds_rows):
        el = ga.get(f"odds-row[{i}]")
        if not el:
            continue
        tb = deck.text(s, el["x"], norm_y(el), el["w"], el["h"],
                       [(f"{label}   {pct}", 13.5, True, color), (items_txt, 10.5, False, INK)])
        deck.register(tb, f"gacha:odds-{rid}", "LAYOUT-GACHA",
                      binds={"file": "js/game/items.js", "pool": rid, "odds": "GACHA_ODDS"},
                      sync="display only — odds/pool change via chat", el=el)

    # ================= 16. LAYOUT SETTINGS =================
    s = deck.slide("LAYOUT-SETTINGS")
    deck.offslide_note(s, "LAYOUT · Settings tab")
    st = load_measure("layout-settings.json")
    el = st["title"]
    deck.register(deck.text(s, el["x"], norm_y(el), 240, el["h"], [("⚙️ Settings", 20, True, INK)]),
                  "settings:title", "LAYOUT-SETTINGS",
                  binds={"file": "js/core/i18n.js", "key": "settings.title"}, sync="text/font", el=el)
    card_meta = [("name", "Pet name"), ("language", "Language"), ("sound", "Sound"),
                 ("data", "Save data"), ("reset", "Reset")]
    for i, (cid, label) in enumerate(card_meta):
        el = st.get(f"card[{i}]")
        if not el:
            continue
        border = "EEC3C3" if cid == "reset" else None
        measured_box(deck, s, "LAYOUT-SETTINGS", el, f"settings:card-{cid}",
                     binds={"file": "styles.css", "selector": ".settings-screen .card"},
                     sync="position/size/colors", line=hex_color(border) if border else None)
        tel = st.get(f"section-title[{i}]")
        if tel:
            deck.register(deck.text(s, tel["x"], norm_y(tel), tel["w"], tel["h"] + 2,
                                    [(label, 15, True, INK)]),
                          f"settings:title-{cid}", "LAYOUT-SETTINGS",
                          binds={"file": "js/core/i18n.js", "key": f"settings.{cid}"}, sync="text/font", el=tel)
    controls = [
        ("name-input", "settings:name-input", "input[type=text]", [("Mochi", 15, True, INK)], "FBFAF5", LINE),
        ("name-save", "settings:name-save", ".btn-secondary", [("Save", 15, True, INK)], "FDF3D7", INK),
        ("lang-ko", "settings:lang-ko", ".lang-btn", [("\U0001F1F0\U0001F1F7 한국어", 15, True, INK)], "FDF3D7", INK),
        ("lang-en", "settings:lang-en", ".lang-btn.lang-active", [("\U0001F1EC\U0001F1E7 English", 15, True, INK)], "8FD9A8", "5CB87F"),
        ("sound-toggle", "settings:sound-toggle", ".btn-secondary", [("Sound: ON", 15, True, INK)], "FDF3D7", INK),
        ("export-btn", "settings:export-btn", ".btn-secondary", [("Copy save code", 15, True, INK)], "FDF3D7", INK),
        ("import-text", "settings:import-box", "textarea", [("paste a save code here…", 11, False, INK_SOFT)], "FBFAF5", LINE),
        ("import-btn", "settings:import-btn", ".btn-secondary", [("Load save code", 15, True, INK)], "FDF3D7", INK),
        ("reset-btn", "settings:reset-btn", ".btn-danger", [("Start over", 15, True, "8A2F2F")], "FFD9D9", "B04A4A"),
    ]
    for src, name, sel, lines, fill, border in controls:
        el = st.get(src)
        if not el:
            continue
        measured_box(deck, s, "LAYOUT-SETTINGS", el, name,
                     binds={"file": "styles.css", "selector": sel}, sync="size/colors/text",
                     text_lines=lines, fill=hex_color(fill), line=hex_color(border))
    el = st.get("about")
    if el:
        deck.register(deck.text(s, 20, norm_y(el), PAGE_W - 40, el["h"],
                                [("WordPet · made for our class · no ads, no purchases", 12, True, INK_SOFT)],
                                align=PP_ALIGN.CENTER),
                      "settings:about", "LAYOUT-SETTINGS",
                      binds={"file": "js/core/i18n.js", "key": "settings.about"}, sync="text/font", el=el)

    # ================= 17. LAYOUT OVERLAYS =================
    s = deck.slide("LAYOUT-OVERLAYS", bg="E8E4DC")
    deck.offslide_note(s, "LAYOUT · Toasts & pop-ups (composed from CSS)")
    toast = deck.box(s, 60, 24, 270, 36, fill=hex_color(INK), radius=18)
    deck.set_text(toast, [("\U0001F331 Welcome back! +6 coins", 13.5, True, "FFFFFF")])
    deck.register(toast, "fx:toast", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".toast"}, sync="colors/size")
    modal = deck.box(s, 25, 96, 340, 150, fill="FFFFFF", line=LINE, radius=16)
    deck.register(modal, "fx:modal-card", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".modal"}, sync="size/colors")
    deck.register(deck.text(s, 40, 116, 310, 44, [("Stop studying?", 15, True, INK),
                                                  ("Progress this session is kept.", 11, False, INK_SOFT)],
                            align=PP_ALIGN.CENTER),
                  "fx:modal-text", "LAYOUT-OVERLAYS",
                  binds={"file": "js/core/i18n.js", "key": "review.quitTitle"}, sync="text/font")
    stay = deck.box(s, 60, 176, 128, 44, fill="FDF3D7", line=INK, radius=14)
    deck.set_text(stay, [("Keep going", 15, True, INK)])
    deck.register(stay, "fx:modal-stay", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".btn-secondary"}, sync="size/colors")
    quitb = deck.box(s, 202, 176, 128, 44, fill="FFD9D9", line="B04A4A", radius=14)
    deck.set_text(quitb, [("Quit", 15, True, "8A2F2F")])
    deck.register(quitb, "fx:modal-quit", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".btn-danger"}, sync="size/colors")
    unlock = deck.box(s, 55, 292, 280, 96, fill="FFFBE8", line="F7D154", lw=3, radius=18)
    deck.set_text(unlock, [("NEW ITEM!", 14, True, "A06A10"), ("Straw Hat", 24, True, INK),
                           ("equip it in Collection", 12, False, INK_SOFT)])
    deck.register(unlock, "fx:unlock-banner", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".unlock-card"}, sync="size/colors")
    evo = deck.box(s, 45, 436, 300, 320, fill="FFFDF4", line="F7D154", lw=3, radius=16)
    deck.register(evo, "fx:evolve-card", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".evolve-inner"}, sync="size/colors")
    deck.register(deck.text(s, 45, 458, 300, 30, [("Evolved!", 22, True, INK)], align=PP_ALIGN.CENTER),
                  "fx:evolve-title", "LAYOUT-OVERLAYS",
                  binds={"file": "js/core/i18n.js", "key": "fx.evolved"}, sync="text/font")
    w, h = px_size("pet-adult-front.png")
    dw = 120.0 * w / h
    p = deck.pic(s, "pet-adult-front.png", 45 + (300 - dw) / 2, 496, dw, 120)
    p.name = "ref:evolve-sprite"
    deck.register(deck.text(s, 45, 626, 300, 24, [("Now a Adult!", 15, True, "A06A10")], align=PP_ALIGN.CENTER),
                  "fx:evolve-stage", "LAYOUT-OVERLAYS",
                  binds={"file": "js/core/i18n.js", "key": "fx.stageOf"}, sync="text/font")
    nice = deck.box(s, 120, 664, 150, 44, fill="8FD9A8", line=INK, radius=14)
    deck.set_text(nice, [("Nice!", 15, True, INK)])
    deck.register(nice, "fx:evolve-btn", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".btn-primary"}, sync="size/colors")
    deck.register(deck.text(s, 20, 770, PAGE_W - 40, 40,
                            [("float text  +10 XP", 17, True, "2C7A4B")], align=PP_ALIGN.CENTER),
                  "fx:float-text", "LAYOUT-OVERLAYS",
                  binds={"file": "styles.css", "selector": ".float-text"}, sync="font/colors")

    deck.prs.save(OUT_PPTX)
    with open(OUT_MANIFEST, "w") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)

    slides = deck.prs.slides
    print(f"saved {OUT_PPTX}")
    print(f"slides: {len(slides._sldIdLst)}  manifest shapes: {len(manifest['shapes'])}")
    for sl in slides:
        named = [sp.name for sp in sl.shapes if ":" in sp.name and not sp.name.startswith(("note:", "ref:"))]
        print(f"  {sl._element.cSld.get('name'):26s} shapes={len(sl.shapes.__iter__.__self__._spTree) - 2:3d} synced={len(named)}")


if __name__ == "__main__":
    main()
