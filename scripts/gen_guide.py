# Builds guide.html — the WordPet game guide, a single self-contained English
# HTML document. Pet sprites are rendered as inline SVG from the same pixel maps
# as js/ui/sprites.js, so the guide always shows the real artwork.
#
# Usage: python3 scripts/gen_guide.py   →   guide.html
#
# HTML is the deliverable: it opens anywhere, stays readable on a phone, and
# needs no toolchain. A print stylesheet is included if a paper copy is wanted.
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PALETTE = {
    "K": "#3b3648", "G": "#8fd9a8", "g": "#6fbf8c", "H": "#aee8c2",
    "W": "#fdfdf6", "w": "#e8e4d8", "L": "#5cb85c", "l": "#7ed07e",
    "P": "#f7a8b8", "p": "#e98ca0", "R": "#e85d5d", "r": "#c74848",
    "Y": "#f7d154", "y": "#e0b73e", "B": "#5d9be8", "b": "#4a7fc4",
    "O": "#f0a35e", "o": "#d18944", "N": "#8a6d4f", "D": "#2a2633",
    "S": "#c9c2b8", "X": "#ffffff",
}

EGG = [
    "....KKKK....", "...KWWWWK...", "..KWWWWWWK..", ".KWWGWWWWWK.",
    ".KWWWWWWGWK.", "KWWWWWWWWWWK", "KWGWWWWWWWWK", "KWWWWWGWWWWK",
    "KWWWWWWWWWWK", ".KWWGWWWWWK.", ".KwWWWWWGwK.", "..KwwWWwwK..",
    "...KKKKKK...",
]
BABY = [
    "...KKKKKKK...", "..KGGGGGGGK..", ".KGHGGGGGGGK.", ".KGGGGGGGGGK.",
    "KGGGGGGGGGGGK", "KGGGGGGGGGGGK", "KGGGGGGGGGGGK", ".KGGGGGGGGgK.",
    "..KGGGGGGgK..", "...KKKKKKK...", "..KgK...KgK..", "...K.....K...",
]
TEEN = [
    ".......KK......", "......KLlK.....", ".....KLLLLK....", "......KLK......",
    "....KKKKKKK....", "...KGGGGGGGK...", "..KGHGGGGGGGK..", ".KGGGGGGGGGGGK.",
    ".KGGGGGGGGGGGK.", "KGGGGGGGGGGGGGK", "KGGGGGGGGGGGGGK", "KGGGGGGGGGGGGGK",
    ".KGGGGGGGGGGgK.", "..KGGGGGGGGgK..", "...KKKKKKKKK...", "...KgK...KgK...",
    "....K.....K....",
]
ADULT = [
    "........KK.......", ".......KLlK......", "...KK.KLLLLK.KK..", "..KGgK.KLK.KgGK..",
    ".KGGgK.....KgGGK.", ".KGGKKKKKKKKKGGK.", ".KGKGGGGGGGGGKGK.", "..KGHGGGGGGGGGK..",
    ".KGGGGGGGGGGGGGK.", ".KGGGGGGGGGGGGGK.", "KGGGGGGGGGGGGGGGK", "KGGGGGGGGGGGGGGGK",
    "KGGGGGGGGGGGGGGGK", "KGGGGGGGGGGGGGGGK", ".KGGGGGGGGGGGGgK.", "..KGGGGGGGGGGgK..",
    "...KKKKKKKKKKK...", "...KgK.....KgK...", "....K.......K....",
]

# happy-face pixel coords per stage, mirroring drawFace() in js/ui/sprites.js
FACES = {
    "baby": {"eyes": [(3, 4), (9, 4)], "mouth": (6, 6), "cheeks": [(2, 6), (10, 6)]},
    "teen": {"eyes": [(4, 7), (10, 7)], "mouth": (7, 9), "cheeks": [(3, 9), (11, 9)]},
    "adult": {"eyes": [(5, 9), (11, 9)], "mouth": (8, 11), "cheeks": [(4, 11), (12, 11)]},
}


def sprite_svg(grid, face=None, width_px=None, cls=""):
    cols, rows = len(grid[0]), len(grid)
    rects = []
    for y, line in enumerate(grid):
        for x, key in enumerate(line):
            if key == ".":
                continue
            rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{PALETTE[key]}"/>')
    if face:
        K = PALETTE["K"]
        for ex, ey in face["eyes"]:  # ^ ^ arc eyes
            rects.append(f'<rect x="{ex-0.5}" y="{ey+0.5}" width="0.5" height="0.5" fill="{K}"/>')
            rects.append(f'<rect x="{ex}" y="{ey}" width="1" height="0.5" fill="{K}"/>')
            rects.append(f'<rect x="{ex+1}" y="{ey+0.5}" width="0.5" height="0.5" fill="{K}"/>')
        mx, my = face["mouth"]
        rects.append(f'<rect x="{mx-1}" y="{my}" width="2.5" height="0.5" fill="{K}"/>')
        rects.append(f'<rect x="{mx-0.5}" y="{my+0.5}" width="1.5" height="0.75" fill="#d96a6a"/>')
        for cx, cy in face["cheeks"]:
            rects.append(f'<rect x="{cx-0.5}" y="{cy}" width="1.5" height="1" fill="rgba(247,168,184,0.75)"/>')
    style = f' style="width:{width_px}px"' if width_px else ""
    return (f'<svg class="sprite {cls}" viewBox="0 0 {cols} {rows}"{style} '
            f'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="pet sprite">{"".join(rects)}</svg>')


# Hero sprites size via CSS class (not inline width) so the media query can
# shrink them on a phone; the rest carry their size inline.
SPR = {
    "EGG_HERO": sprite_svg(EGG, cls="h-egg"),
    "EGG": sprite_svg(EGG, width_px=54),
    "BABY_HERO": sprite_svg(BABY, FACES["baby"], cls="h-baby"),
    "BABY": sprite_svg(BABY, FACES["baby"], width_px=62),
    "BABY_MOCK": sprite_svg(BABY, FACES["baby"], width_px=44),
    "TEEN": sprite_svg(TEEN, FACES["teen"], width_px=74),
    "TEEN_HERO": sprite_svg(TEEN, FACES["teen"], cls="h-teen"),
    "ADULT": sprite_svg(ADULT, FACES["adult"], width_px=88),
    "ADULT_HERO": sprite_svg(ADULT, FACES["adult"], cls="h-adult"),
}

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>WordPet — Game Guide</title>
<style>
  :root {
    --bg: #f2f7ee; --card: #ffffff; --ink: #3b3648; --ink-soft: #7a748a;
    --line: #e3e0d8; --mint: #8fd9a8; --mint-dark: #5cb87f; --sky: #aee3f5;
    --sun: #f7d154; --coral: #f2777a; --pink: #f7a8b8; --blue: #5d9be8;
    --radius: 16px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--ink);
    font-family: "Apple SD Gothic Neo", "Noto Sans KR", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    line-height: 1.6;
    padding: 0 20px 80px;
  }
  .wrap { max-width: 940px; margin: 0 auto; }
  .sprite { image-rendering: pixelated; display: block; }

  /* ---------- hero ---------- */
  .hero { text-align: center; padding: 48px 0 30px; }
  .hero .kicker { font-size: 14px; font-weight: 800; color: var(--ink-soft); letter-spacing: 0.5px; }
  .hero h1 { font-size: 44px; font-weight: 900; margin: 6px 0 4px; letter-spacing: -0.5px; }
  .hero .tagline { font-size: 17px; font-weight: 700; color: var(--ink-soft); }
  .hero-stage {
    margin: 26px auto 20px;
    max-width: 560px;
    border: 3px solid var(--ink);
    border-radius: 22px;
    background: linear-gradient(#aee3f5, #e8f8ee 72%, #a8dd9c 72%);
    padding: 34px 20px 18px;
    display: flex;
    align-items: flex-end;
    justify-content: center;
    gap: 34px;
  }
  .hero-stage .sprite { height: auto; }
  .h-egg { width: 76px; }
  .h-baby { width: 64px; }
  .h-teen { width: 78px; }
  .h-adult { width: 104px; }
  .pills { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
  .pill {
    background: #fff; border: 2px solid var(--line); border-radius: 999px;
    padding: 4px 14px; font-size: 13px; font-weight: 800;
  }
  .pill.mint { background: #eafaf0; border-color: var(--mint); color: #2c7a4b; }
  .pill.sun { background: #fdf6dc; border-color: var(--sun); color: #8a6d1a; }
  .url {
    display: inline-block; margin-top: 18px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 15px; font-weight: 700; color: var(--ink);
    background: #fff; border: 2px solid var(--line); border-radius: 10px; padding: 7px 14px;
  }

  /* ---------- table of contents ---------- */
  .toc {
    background: #fff; border: 2px solid var(--line); border-radius: var(--radius);
    padding: 16px 20px; margin: 8px 0 34px;
  }
  .toc h2 { font-size: 13px; text-transform: uppercase; letter-spacing: 1px; color: var(--ink-soft); margin-bottom: 10px; }
  .toc ol { list-style: none; display: flex; flex-wrap: wrap; gap: 6px 10px; }
  .toc a {
    display: block; text-decoration: none; color: var(--ink); font-weight: 700; font-size: 14px;
    background: #f6f9f2; border: 1.5px solid var(--line); border-radius: 999px; padding: 4px 13px;
  }
  .toc a:hover { background: #eafaf0; border-color: var(--mint); }

  /* ---------- sections ---------- */
  section { margin: 0 0 34px; scroll-margin-top: 16px; }
  h2.sec { font-size: 25px; font-weight: 900; margin-bottom: 4px; }
  .sec-sub { color: var(--ink-soft); font-weight: 700; font-size: 14.5px; margin-bottom: 16px; }
  .card {
    background: var(--card); border: 2px solid var(--line); border-radius: var(--radius);
    padding: 18px 20px; box-shadow: 0 2px 0 rgba(59,54,72,0.08);
  }
  .card + .card { margin-top: 14px; }
  h3 { font-size: 16.5px; font-weight: 800; margin-bottom: 8px; }
  p + h3, ul + h3, table + h3 { margin-top: 16px; }
  .muted { color: var(--ink-soft); }
  .small { font-size: 13.5px; }
  p { margin-bottom: 8px; }
  ul, ol.plain { margin: 0 0 4px 20px; }
  li { margin-bottom: 5px; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: start; }
  .grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  @media (max-width: 760px) { .grid2, .grid3 { grid-template-columns: 1fr; } }

  table { border-collapse: collapse; width: 100%; font-size: 14px; margin-top: 4px; }
  th, td { border: 1.5px solid var(--line); padding: 7px 11px; text-align: left; vertical-align: top; }
  th { background: #eef4e9; font-size: 13px; font-weight: 800; }
  td b { white-space: nowrap; }
  .tbl-scroll { overflow-x: auto; }

  .callout {
    background: #fdf6dc; border: 2px solid var(--sun); border-radius: 12px;
    padding: 11px 15px; font-size: 14px; font-weight: 600; color: #7a5f12; margin-top: 12px;
  }
  .callout.mint { background: #eafaf0; border-color: var(--mint); color: #24663f; }

  /* ---------- core loop ---------- */
  .loop { display: flex; align-items: stretch; gap: 8px; flex-wrap: wrap; }
  .loop .step {
    flex: 1; min-width: 130px; background: #f6f9f2; border: 2px solid var(--line);
    border-radius: 12px; padding: 12px 10px; text-align: center;
  }
  .loop .step .big { font-size: 26px; }
  .loop .step b { display: block; font-size: 14px; margin-top: 4px; }
  .loop .step span { font-size: 12.5px; color: var(--ink-soft); display: block; line-height: 1.45; }
  .loop .arr { align-self: center; font-size: 20px; font-weight: 900; color: var(--mint-dark); }
  @media (max-width: 760px) { .loop .arr { display: none; } }

  /* ---------- phone mockups ---------- */
  .mock-row { display: flex; gap: 26px; align-items: flex-start; flex-wrap: wrap; }
  .phone {
    width: 232px; height: 452px; flex: none; position: relative; overflow: hidden;
    border: 3px solid var(--ink); border-radius: 22px; background: var(--bg);
  }
  /* home mockup: full-bleed stage */
  .p-sky { position: absolute; inset: 0 0 62px 0; background: linear-gradient(#aee3f5, #e8f8ee); }
  .p-ground { position: absolute; left: 0; right: 0; bottom: 34px; height: 46px; background: #a8dd9c; }
  .p-sun { position: absolute; top: 62px; right: 22px; width: 26px; height: 26px; border-radius: 50%; background: #ffe08a; }
  .p-cloud { position: absolute; top: 76px; left: 26px; width: 34px; height: 12px; border-radius: 999px; background: rgba(255,255,255,0.9); }
  .p-hud { position: absolute; top: 0; left: 0; right: 0; padding: 8px 9px 0; display: flex; flex-direction: column; gap: 6px; }
  .p-topbar { display: flex; justify-content: space-between; align-items: center; }
  .p-name { font-size: 12px; font-weight: 900; }
  .p-chip {
    border: 1.5px solid var(--mint-dark); background: #eafaf0; border-radius: 999px;
    font-size: 8px; font-weight: 800; padding: 1px 6px; color: #2c7a4b;
  }
  .p-chip.gold { background: #fdf6dc; border-color: var(--sun); color: #8a6d1a; }
  .p-xp {
    background: rgba(255,255,255,0.85); border: 1.5px solid var(--line); border-radius: 9px;
    padding: 5px 8px; display: flex; align-items: center; gap: 6px; font-size: 9px; font-weight: 800;
  }
  .p-bar { flex: 1; height: 7px; border: 1.5px solid var(--line); border-radius: 999px; background: #eeece4; overflow: hidden; }
  .p-bar i { display: block; height: 100%; width: 46%; background: linear-gradient(90deg, var(--sun), #f0a860); }
  .p-pet { position: absolute; left: 50%; transform: translateX(-50%); bottom: 76px; }
  .p-bubble {
    position: absolute; left: 50%; transform: translateX(-50%); bottom: 128px;
    background: rgba(255,255,255,0.95); border: 2px solid var(--ink); border-radius: 9px;
    padding: 3px 9px; font-size: 9.5px; font-weight: 700; white-space: nowrap;
  }
  .p-fab {
    position: absolute; right: 10px; bottom: 44px; width: 42px; height: 42px;
    border: 2px solid var(--ink); border-radius: 13px; background: var(--mint);
    display: flex; align-items: center; justify-content: center; font-size: 20px;
    box-shadow: 0 3px 0 var(--ink);
  }
  .p-badge {
    position: absolute; top: -6px; right: -5px; background: var(--coral); color: #fff;
    border: 2px solid #fff; border-radius: 999px; min-width: 17px; height: 17px;
    font-size: 9px; font-weight: 800; display: flex; align-items: center; justify-content: center;
  }
  .p-nav {
    position: absolute; left: 0; right: 0; bottom: 0; height: 34px;
    background: rgba(255,255,255,0.96); border-top: 1.5px solid var(--line);
    display: flex; align-items: center;
  }
  .p-nav div { flex: 1; text-align: center; font-size: 7.5px; font-weight: 800; color: var(--ink-soft); }
  .p-nav div.on { color: var(--ink); }
  .p-nav div span { display: block; font-size: 12px; }
  /* generic panel mockup (settings/summary) */
  .p-panel { position: absolute; inset: 0; padding: 9px; display: flex; flex-direction: column; gap: 6px; }
  .p-card {
    background: #fff; border: 1.5px solid var(--line); border-radius: 9px;
    padding: 6px 8px; font-size: 9.5px; font-weight: 700;
  }
  .p-card.danger { border-color: #eec3c3; }
  .p-title { font-size: 12px; font-weight: 900; margin-bottom: 2px; }

  .callouts { flex: 1; min-width: 260px; }
  .callouts ol { list-style: none; display: flex; flex-direction: column; gap: 9px; margin: 0; }
  .callouts li { display: flex; gap: 10px; align-items: flex-start; }
  /* direct children only — nested <b> inside the description must stay inline,
     and the number badge must keep its own colour and centring */
  .callouts li > div > b { display: block; font-size: 14.5px; }
  .callouts li > div > span { display: block; font-size: 13.5px; color: var(--ink-soft); line-height: 1.5; }
  .callouts .num {
    flex: none; width: 21px; height: 21px; border-radius: 50%; background: var(--coral);
    color: #fff; font-weight: 800; font-size: 12px; display: flex; align-items: center;
    justify-content: center; margin-top: 2px; line-height: 1;
  }

  /* ---------- nav map ---------- */
  .destgrid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  @media (max-width: 760px) { .destgrid { grid-template-columns: 1fr; } }
  .dest { display: flex; gap: 10px; align-items: flex-start; background: #f6f9f2; border: 2px solid var(--line); border-radius: 12px; padding: 10px 12px; }
  .dest .ic { font-size: 20px; line-height: 1.2; }
  .dest b { display: block; font-size: 14.5px; }
  .dest span { font-size: 13px; color: var(--ink-soft); line-height: 1.5; }

  /* ---------- question formats ---------- */
  .fmt-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
  @media (max-width: 900px) { .fmt-grid { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 520px) { .fmt-grid { grid-template-columns: 1fr; } }
  .fmt { background: #f6f9f2; border: 2px solid var(--line); border-radius: 12px; padding: 11px; }
  .fmt h4 { font-size: 13.5px; font-weight: 800; }
  .fmt .tag { display: block; font-size: 11px; color: var(--ink-soft); font-weight: 700; margin: 2px 0 9px; line-height: 1.4; }
  .fmt .q { text-align: center; font-weight: 900; font-size: 17px; padding: 3px 0 8px; }
  .fmt .q.kr { font-size: 15px; }
  .fmt .q.sm { font-size: 12.5px; }
  .opt {
    border: 1.5px solid var(--ink); border-radius: 8px; background: #fff; text-align: center;
    font-size: 11.5px; font-weight: 700; padding: 4px 0; margin-bottom: 5px;
  }
  .opt.ok { background: var(--mint); border-color: var(--mint-dark); }
  .tilerow { display: flex; gap: 3px; justify-content: center; margin-bottom: 5px; }
  .slot {
    width: 19px; height: 22px; border: 1.5px dashed #bdb8ac; border-radius: 5px; background: #fff;
    display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 12px;
  }
  .slot.f { border-style: solid; border-color: var(--ink); background: #eafaf0; }
  .tile {
    width: 21px; height: 23px; border: 1.5px solid var(--ink); border-radius: 5px; background: #fdf3d7;
    display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 12px;
  }
  .tile.used { opacity: 0.3; }

  /* ---------- evolution ---------- */
  .evo { display: flex; align-items: flex-end; justify-content: space-around; flex-wrap: wrap; gap: 10px; padding: 6px 0; }
  .evo .st { text-align: center; display: flex; flex-direction: column; align-items: center; gap: 6px; }
  .evo .st b { font-size: 14.5px; }
  .evo .st span { font-size: 12px; color: var(--ink-soft); }
  .evo .arr { font-size: 20px; font-weight: 900; color: var(--mint-dark); padding-bottom: 26px; }
  @media (max-width: 760px) { .evo .arr { display: none; } }

  .srs-line { display: flex; align-items: center; gap: 7px; justify-content: center; flex-wrap: wrap; margin: 12px 0 8px; }
  .srs-line .d { border: 2px solid var(--mint-dark); background: #eafaf0; border-radius: 999px; padding: 3px 12px; font-weight: 800; font-size: 13px; color: #24663f; }
  .srs-line .a { color: var(--mint-dark); font-weight: 900; }

  .qa { margin-bottom: 12px; }
  .qa b { display: block; font-size: 14.5px; }
  .qa p { font-size: 13.5px; color: var(--ink-soft); margin: 0; }

  footer { text-align: center; color: var(--ink-soft); font-size: 13px; font-weight: 700; padding: 24px 0 0; border-top: 2px solid var(--line); margin-top: 34px; }

  /* ---------- phones ---------- */
  @media (max-width: 560px) {
    body { padding: 0 12px 60px; }
    .hero { padding: 30px 0 18px; }
    .hero h1 { font-size: 28px; }
    .hero .kicker { font-size: 12px; }
    .hero .tagline { font-size: 15px; }
    .hero-stage { gap: 12px; padding: 22px 10px 12px; border-radius: 16px; }
    .h-egg { width: 42px; }
    .h-baby { width: 36px; }
    .h-teen { width: 44px; }
    .h-adult { width: 58px; }
    .url { font-size: 12px; word-break: break-all; }
    h2.sec { font-size: 21px; }
    .card { padding: 14px 15px; }
    .phone { width: 100%; max-width: 232px; }
    .callouts { min-width: 0; }
  }

  @media print {
    body { background: #fff; padding: 0; }
    .toc { display: none; }
    section { page-break-inside: avoid; }
    .card { box-shadow: none; }
  }
</style>
</head>
<body>
<div class="wrap">

  <header class="hero">
    <div class="kicker">HANSOL TEACHER'S ENGLISH CLASS 🌱</div>
    <h1>WordPet — Game Guide</h1>
    <div class="tagline">A pixel pet that grows only when you study English words.</div>
    <div class="hero-stage">
      @EGG_HERO@ @BABY_HERO@ @TEEN_HERO@ @ADULT_HERO@
    </div>
    <div class="pills">
      <span class="pill mint">No payments</span>
      <span class="pill mint">No ads</span>
      <span class="pill mint">No sign-up</span>
      <span class="pill sun">Data stays on your phone</span>
    </div>
    <a class="url" href="https://hansol-t0581.github.io/wordpet/">https://hansol-t0581.github.io/wordpet/</a>
  </header>

  <nav class="toc">
    <h2>Contents</h2>
    <ol>
      <li><a href="#new">What's new in v1.2</a></li>
      <li><a href="#loop">How the game works</a></li>
      <li><a href="#home">The Home screen</a></li>
      <li><a href="#nav">Where every button goes</a></li>
      <li><a href="#study">The study session</a></li>
      <li><a href="#growth">Growth &amp; evolution</a></li>
      <li><a href="#streak">Streaks</a></li>
      <li><a href="#rewards">Milestones &amp; collection</a></li>
      <li><a href="#coins">Coins &amp; gacha</a></li>
      <li><a href="#settings">Settings &amp; backup</a></li>
      <li><a href="#faq">FAQ</a></li>
    </ol>
  </nav>

  <!-- ======================= WHAT'S NEW ======================= -->
  <section id="new">
    <h2 class="sec">🆕 What's new in v1.2</h2>
    <p class="sec-sub">If you played an earlier version, here is everything that changed.</p>
    <div class="card">
      <div class="tbl-scroll">
        <table>
          <tr><th style="width:130px"></th><th>Before</th><th>Now (v1.2)</th></tr>
          <tr>
            <td><b>Feeding</b></td>
            <td>Food piled up every 8 hours and you had to feed the pet to keep it full.</td>
            <td><b>Gone.</b> No food, no hunger, no sleeping pet. The pet grows from daily practice alone.</td>
          </tr>
          <tr>
            <td><b>Pet mood</b></td>
            <td>Grumpy when hungry; fell asleep if left too long.</td>
            <td>😊 happy on a day you studied, 🙂 fine otherwise. That's the whole system.</td>
          </tr>
          <tr>
            <td><b>Exam mode</b></td>
            <td>A settings option that froze your streak for up to 2 weeks.</td>
            <td><b>Removed.</b> The weekly grace days (below) already cover busy weeks.</td>
          </tr>
          <tr>
            <td><b>Home screen</b></td>
            <td>The pet sat in a small framed box with a wide Study button beneath it.</td>
            <td>The scene fills the whole screen, and Study is a small floating icon button.</td>
          </tr>
          <tr>
            <td><b>Language</b></td>
            <td>Korean only.</td>
            <td>Opens in <b>English</b> by default; switch to 한국어 anytime in Settings.</td>
          </tr>
        </table>
      </div>
      <div class="callout mint">
        Already playing? Nothing is lost. Your XP, level, items, streak and review schedule all carry over,
        and if your game was already in Korean it stays in Korean until you change it yourself.
      </div>
    </div>
  </section>

  <!-- ======================= CORE LOOP ======================= -->
  <section id="loop">
    <h2 class="sec">🎮 How the game works</h2>
    <p class="sec-sub">The entire game is one short loop you repeat once a day.</p>
    <div class="card">
      <div class="loop">
        <div class="step"><div class="big">📚</div><b>1. Study daily</b><span>Up to 10 review cards + 5 new words</span></div>
        <div class="arr">→</div>
        <div class="step"><div class="big">⭐</div><b>2. Earn XP</b><span>Only correct answers give XP</span></div>
        <div class="arr">→</div>
        <div class="step"><div class="big">🐣</div><b>3. Pet grows</b><span>Egg → Baby → Teen → Adult</span></div>
        <div class="arr">→</div>
        <div class="step"><div class="big">🎁</div><b>4. Coins &amp; style</b><span>Dress your pet with rewards</span></div>
      </div>
    </div>

    <div class="grid3" style="margin-top:14px">
      <div class="card">
        <h3>📖 Study is the only way up</h3>
        <p class="small muted">XP comes from answering correctly — nothing else. You cannot wait, pay, or spend coins to level up. Your pet's level <em>is</em> how much you studied.</p>
      </div>
      <div class="card">
        <h3>💚 Your pet cannot die</h3>
        <p class="small muted">There is no food and no hunger. Take a week off, take the whole holiday off — your pet and your level are exactly where you left them.</p>
      </div>
      <div class="card">
        <h3>📋 Every rule is public</h3>
        <p class="small muted">Gacha odds, milestone conditions, XP amounts — all visible inside the game. Nothing is hidden from you.</p>
      </div>
    </div>

    <div class="card">
      <h3>⭐ Every way to earn XP</h3>
      <div class="tbl-scroll">
        <table>
          <tr><th>What you do</th><th style="width:110px">XP</th><th>Notes</th></tr>
          <tr><td>Answer a card <b>correctly on the first try</b></td><td><b>+10 XP</b></td><td>The best reward — aim for this</td></tr>
          <tr><td>Get it wrong, then <b>answer it right when it returns</b></td><td><b>+5 XP</b></td><td>Wrong cards come back later in the same session</td></tr>
          <tr><td>Answer correctly in <b>Practice mode</b></td><td><b>+5 XP</b></td><td>Bonus XP for the first 10 cards each day</td></tr>
          <tr><td>Waiting, spending coins, opening capsules</td><td>0 XP</td><td>Nothing but studying moves your pet</td></tr>
        </table>
      </div>
    </div>
  </section>

  <!-- ======================= HOME ======================= -->
  <section id="home">
    <h2 class="sec">🏠 The Home screen</h2>
    <p class="sec-sub">Your pet's world fills the screen. Everything else floats on top of it.</p>
    <div class="card">
      <div class="mock-row">
        <div class="phone">
          <div class="p-sky"></div>
          <div class="p-sun"></div>
          <div class="p-cloud"></div>
          <div class="p-ground"></div>
          <div class="p-bubble">Hello!</div>
          <div class="p-pet">@BABY_MOCK@</div>
          <div class="p-hud">
            <div class="p-topbar">
              <span><span class="p-name">콩이</span> <span class="p-chip">Baby Lv.1</span></span>
              <span><span class="p-chip gold">🪙 45</span> <span class="p-chip gold">🔥 1d</span></span>
            </div>
            <div class="p-xp"><span>Lv 1</span><span class="p-bar"><i></i></span><span>46/100</span></div>
          </div>
          <div class="p-fab">📚<span class="p-badge">5</span></div>
          <div class="p-nav">
            <div class="on"><span>🏠</span>Home</div>
            <div><span>👒</span>Collection</div>
            <div><span>🎰</span>Gacha</div>
            <div><span>⚙️</span>Settings</div>
          </div>
        </div>
        <div class="callouts">
          <ol>
            <li><span class="num">1</span><div><b>Pet name &amp; stage</b><span>Your pet's name plus its current stage and level. Rename it in Settings.</span></div></li>
            <li><span class="num">2</span><div><b>🪙 Coins &amp; 🔥 streak</b><span>Coins saved up and days studied in a row. Always visible at the top.</span></div></li>
            <li><span class="num">3</span><div><b>The pet's world</b><span>Fills the whole screen. Tap your pet and it hops and says something. It looks happier on days you've studied. Change the background in the Collection.</span></div></li>
            <li><span class="num">4</span><div><b>XP bar</b><span>How close you are to the next level. It only fills when you study.</span></div></li>
            <li><span class="num">5</span><div><b>📚 Study button</b><span>The small square icon floating above the grass. The red number is how many cards are waiting today. Tap it to start. When today's work is done it becomes <b>Practice</b> and the number disappears.</span></div></li>
          </ol>
        </div>
      </div>
    </div>
  </section>

  <!-- ======================= NAV MAP ======================= -->
  <section id="nav">
    <h2 class="sec">🧭 Where every button goes</h2>
    <p class="sec-sub">Four tabs along the bottom, plus the screens the game shows you on its own.</p>
    <div class="card">
      <h3>The bottom tabs</h3>
      <div class="destgrid">
        <div class="dest"><span class="ic">🏠</span><div><b>Home</b><span>Your pet, your XP bar, and the Study button. The screen you start on.</span></div></div>
        <div class="dest"><span class="ic">👒</span><div><b>Collection</b><span>Your wardrobe: put items on and take them off, read the milestone goals, and switch backgrounds.</span></div></div>
        <div class="dest"><span class="ic">🎰</span><div><b>Gacha</b><span>Spend 100 coins on a capsule. Decorations only, with every odd printed on the screen.</span></div></div>
        <div class="dest"><span class="ic">⚙️</span><div><b>Settings</b><span>Pet name, language, sound, save backup, and reset.</span></div></div>
      </div>
      <div class="callout">
        📚 Tapping <b>Study</b> opens a full-screen session and hides the tabs until you finish or quit.
        When it ends you pass through a summary screen and land back on Home.
      </div>
    </div>

    <div class="card">
      <h3>Screens the game shows you</h3>
      <div class="tbl-scroll">
        <table>
          <tr><th style="width:180px">Screen</th><th>When you see it</th></tr>
          <tr><td><b>🥚 You found an egg!</b></td><td>The very first time you open the game. Name your egg (you can rename it later).</td></tr>
          <tr><td><b>🐣 Evolution</b></td><td>The moment your pet reaches a new stage — it takes over the screen to celebrate.</td></tr>
          <tr><td><b>🎁 New item banner</b></td><td>When you hit a milestone. Go to the Collection to wear it.</td></tr>
          <tr><td><b>🌱 Welcome back</b></td><td>When you return after a while, showing the coins that piled up.</td></tr>
        </table>
      </div>
    </div>
  </section>

  <!-- ======================= STUDY ======================= -->
  <section id="study">
    <h2 class="sec">📚 The study session</h2>
    <p class="sec-sub">Five minutes a day is enough.</p>

    <div class="card">
      <h3>How today's cards are chosen</h3>
      <p class="small">
        <b>1.</b> Cards that are <b>due for review</b> come first — up to 10.
        <b>2.</b> Any space left is filled with <b>new words</b>, up to 5 a day.
        <b>3.</b> If there are none of either, you get <b>Practice mode</b>: 10 random words you've already learned.
      </p>
      <p class="small muted">Every new word is introduced first — the word, its meaning, and an example sentence. Tap <b>Got it!</b> and the question begins.</p>
    </div>

    <div class="card">
      <h3>Four question types — they get harder as a word sinks in</h3>
      <div class="fmt-grid">
        <div class="fmt">
          <h4>① Pick the meaning</h4><span class="tag">English → Korean · from the first day</span>
          <div class="q">borrow</div>
          <div class="opt">가르치다</div><div class="opt ok">빌리다 ✓</div><div class="opt">배우다</div>
        </div>
        <div class="fmt">
          <h4>② Pick the word</h4><span class="tag">Korean → English · once it's familiar</span>
          <div class="q kr">빌리다</div>
          <div class="opt">teach</div><div class="opt ok">borrow ✓</div><div class="opt">learn</div>
        </div>
        <div class="fmt">
          <h4>③ Letter tiles</h4><span class="tag">Spell it out · after 3 correct answers</span>
          <div class="q kr">빌리다</div>
          <div class="tilerow"><span class="slot f">b</span><span class="slot f">o</span><span class="slot"></span><span class="slot"></span><span class="slot"></span><span class="slot"></span></div>
          <div class="tilerow"><span class="tile used">b</span><span class="tile">r</span><span class="tile">w</span><span class="tile used">o</span><span class="tile">k</span></div>
        </div>
        <div class="fmt">
          <h4>④ Fill the blank</h4><span class="tag">Learn it in context · well-known words</span>
          <div class="q sm">Can I ___ your pencil?</div>
          <div class="opt ok">borrow ✓</div><div class="opt">teach</div>
        </div>
      </div>
    </div>

    <div class="grid2" style="margin-top:14px">
      <div class="card">
        <h3>Session rules</h3>
        <ul class="small">
          <li><b>Get one wrong and it comes back</b> later in the same session. Answer it right then for +5 XP.</li>
          <li>Quit with ✕ any time — <b>the XP you already earned is saved</b>.</li>
          <li>Wrong answers <b>show you the correct one</b> before moving on. Take a second to read it.</li>
          <li>Questions change daily, but everyone gets the same ones on the same day — compare with a friend!</li>
        </ul>
      </div>
      <div class="card">
        <h3>The summary screen</h3>
        <div class="phone" style="width:100%; height:auto; border-width:2px; padding:12px; background:#fff; position:relative">
          <div style="text-align:center; font-weight:900; font-size:15px; margin-bottom:8px">🎉 Today's study is done!</div>
          <div style="display:flex; gap:6px; text-align:center">
            <div class="p-card" style="flex:1"><b style="color:var(--mint-dark); font-size:15px">+50</b><br/>XP</div>
            <div class="p-card" style="flex:1"><b style="color:var(--mint-dark); font-size:15px">+15</b><br/>🪙 Coins</div>
            <div class="p-card" style="flex:1"><b style="color:var(--mint-dark); font-size:15px">1</b><br/>🔥 Day streak</div>
          </div>
        </div>
        <p class="small muted" style="margin-top:9px">Coins: <b>+10 for finishing</b> a session, <b>+1 per correct answer</b>. Finishing your first session of the day adds +1 to your streak.</p>
      </div>
    </div>
  </section>

  <!-- ======================= GROWTH ======================= -->
  <section id="growth">
    <h2 class="sec">🐣 Growth &amp; evolution</h2>
    <p class="sec-sub">Your pet grows exactly as much as you study — no more, no less.</p>

    <div class="card">
      <div class="evo">
        <div class="st">@EGG@<b>Egg</b><span>Lv.0 · the start</span></div>
        <div class="arr">→</div>
        <div class="st">@BABY@<b>Baby</b><span>Lv.1–4 · hatches at 50 XP</span></div>
        <div class="arr">→</div>
        <div class="st">@TEEN@<b>Teen</b><span>Lv.5–9</span></div>
        <div class="arr">→</div>
        <div class="st">@ADULT@<b>Adult</b><span>Lv.10 · the top</span></div>
      </div>
    </div>

    <div class="grid2" style="margin-top:14px">
      <div class="card">
        <h3>XP needed per level</h3>
        <div class="tbl-scroll">
          <table>
            <tr><th>Level</th><th>To next</th><th>Total</th></tr>
            <tr><td>Lv.0 → 1 (hatch!)</td><td>50 XP</td><td>50</td></tr>
            <tr><td>Lv.1 → 2</td><td>100 XP</td><td>150</td></tr>
            <tr><td>Lv.2 → 3</td><td>140 XP</td><td>290</td></tr>
            <tr><td>Lv.3 → 4</td><td>180 XP</td><td>470</td></tr>
            <tr><td>Lv.4 → 5 (Teen!)</td><td>220 XP</td><td>690</td></tr>
            <tr><td class="muted">… +40 more each level</td><td class="muted">…</td><td class="muted">…</td></tr>
            <tr><td>Lv.9 → 10 (Adult!)</td><td>420 XP</td><td><b>2,390</b></td></tr>
          </table>
        </div>
        <p class="small muted" style="margin-top:8px">At 100 XP a day (10 cards right on the first try) an egg reaches Adult in about a month.</p>
      </div>
      <div class="card">
        <h3>Your pet's mood</h3>
        <p class="small">Since v1.2 there are only two moods, and neither needs managing:</p>
        <div class="tbl-scroll">
          <table>
            <tr><th style="width:100px">Mood</th><th>When</th></tr>
            <tr><td>😊 <b>Happy</b></td><td>On a day you finished a study session</td></tr>
            <tr><td>🙂 <b>Fine</b></td><td>Any day you haven't studied yet</td></tr>
          </table>
        </div>
        <div class="callout mint">Hunger, sadness and sleeping are gone for good. Come back after a long break and your pet — and your level — are exactly as you left them.</div>
      </div>
    </div>

    <div class="card">
      <h3>🧠 Why WordPet is clever: spaced repetition</h3>
      <p class="small">Each time you get a word right, its next review is pushed further away — so it comes back just as you're about to forget it. That's the science of remembering, built in.</p>
      <div class="srs-line">
        <span class="d">tomorrow</span><span class="a">→</span>
        <span class="d">3 days</span><span class="a">→</span>
        <span class="d">8 days</span><span class="a">→</span>
        <span class="d">20 days</span><span class="a">→</span>
        <span class="d">…</span><span class="a">→</span>
        <span class="d">180 days max</span>
      </div>
      <p class="small muted">Get one wrong and it restarts from tomorrow. Words you keep missing show up more often — that is the system working, not you failing. It's also why <b>a little every day</b> beats one long cram.</p>
    </div>
  </section>

  <!-- ======================= STREAK ======================= -->
  <section id="streak">
    <h2 class="sec">🔥 Streaks</h2>
    <p class="sec-sub">Rewarding, but never punishing.</p>
    <div class="card">
      <ul class="small">
        <li>Finish your <b>first session of the day</b> and your streak goes up by 1.</li>
        <li><b>Two grace days every week</b> (Monday–Sunday): miss up to two days and your streak survives. A normal weekend costs you nothing.</li>
        <li>If it does break, <b>your best streak is still recorded</b> and nothing else is lost. No guilt-tripping — just "Welcome back!"</li>
      </ul>
      <div class="callout">
        <b>Exam mode is gone in v1.2.</b> It used to freeze your streak for up to two weeks, but the two weekly grace
        days already cover busy stretches — and your level, items and review schedule were never at risk anyway.
      </div>
    </div>
  </section>

  <!-- ======================= MILESTONES ======================= -->
  <section id="rewards">
    <h2 class="sec">🏅 Milestones &amp; collection</h2>
    <p class="sec-sub">Fixed goals, guaranteed rewards, zero luck involved.</p>
    <div class="card">
      <h3>All 8 milestone rewards</h3>
      <div class="tbl-scroll">
        <table>
          <tr><th style="width:130px">Item</th><th>How to earn it</th><th style="width:130px">Item</th><th>How to earn it</th></tr>
          <tr><td>🏷️ Name Tag</td><td>Hatch the egg (50 XP)</td><td>👑 Crown</td><td>500 correct answers</td></tr>
          <tr><td>🧣 Scarf</td><td>7-day streak</td><td>🎒 Backpack</td><td>Reach Teen (Lv.5)</td></tr>
          <tr><td>🧢 Cap</td><td>30-day streak</td><td>🥇 Gold Medal</td><td>Reach Adult (Lv.10)</td></tr>
          <tr><td>👓 Glasses</td><td>100 correct answers</td><td>✏️ Pencil</td><td>Finish a fill-in-the-blank session</td></tr>
        </table>
      </div>
      <p class="small muted" style="margin-top:8px">This table is always visible in the Collection, so you can see your next goal from day one. Reach it and a 🎁 banner appears — then go put the item on.</p>
    </div>

    <div class="card">
      <h3>Using the Collection</h3>
      <div class="destgrid">
        <div class="dest"><span class="ic">🏅</span><div><b>Milestone rewards</b><span>The 8 above. Locked ones show what you need to do. Tap one you own to wear or remove it.</span></div></div>
        <div class="dest"><span class="ic">🎰</span><div><b>Capsule items</b><span>The 11 gacha decorations. Ones you don't own yet show as ???.</span></div></div>
        <div class="dest"><span class="ic">🖼️</span><div><b>Backgrounds</b><span>Meadow by default, plus Beach, Cherry Blossom and Space. Tap to change your pet's world.</span></div></div>
        <div class="dest"><span class="ic">🧢</span><div><b>One item per spot</b><span>Head, face, neck, body and hands each hold one item — a new one replaces the old.</span></div></div>
      </div>
    </div>
  </section>

  <!-- ======================= COINS ======================= -->
  <section id="coins">
    <h2 class="sec">🪙 Coins &amp; gacha</h2>
    <p class="sec-sub">For decoration only — coins can never buy progress.</p>

    <div class="card">
      <h3>Every way to get coins</h3>
      <div class="tbl-scroll">
        <table>
          <tr><th>How</th><th style="width:130px">Coins</th><th>Notes</th></tr>
          <tr><td>📚 Finish a study session</td><td><b>+10</b></td><td>Every session</td></tr>
          <tr><td>✅ Each correct answer</td><td><b>+1</b></td><td>Added to your session total</td></tr>
          <tr><td>⏰ Simply waiting</td><td><b>+2 per hour</b></td><td>Counted when you open the app; up to 100 at once (about 2 days), and at most 14 days' worth</td></tr>
        </table>
      </div>
      <div class="callout mint">Coins buy decorations and nothing else. XP and your review schedule are never for sale.</div>
    </div>

    <div class="card">
      <h3>🎰 Capsule gacha — odds and contents, fully public</h3>
      <div class="grid2">
        <div>
          <ul class="small">
            <li><b>100 coins</b> per capsule. Decorations only.</li>
            <li>Already own it? You get <b>30 coins back</b>.</li>
            <li>The odds and the full item list are printed right on the gacha screen — the same table you see here.</li>
            <li>The button locks until you have 100 coins, so you can't overspend.</li>
          </ul>
        </div>
        <div class="tbl-scroll">
          <table>
            <tr><th>Rarity</th><th style="width:64px">Odds</th><th>Items</th></tr>
            <tr><td><b>Common</b></td><td>60%</td><td>🎀 Ribbon · 🎀 Bow Tie · 🌸 Flower · 🍀 Four-leaf Clover</td></tr>
            <tr><td style="color:var(--blue)"><b>Rare</b></td><td>30%</td><td>👒 Straw Hat · 🕶️ Sunglasses · 🎈 Balloon · 🏖️ Beach Background</td></tr>
            <tr><td style="color:#8a4bbf"><b>Epic</b></td><td>10%</td><td>🦸 Cape · 🌸 Cherry Blossom Background · 🌌 Space Background</td></tr>
          </table>
        </div>
      </div>
      <p class="small muted" style="margin-top:10px"><b>Tip:</b> studying (+10–20) plus waiting (up to +48 a day) means a capsule roughly every 2–3 days. All three backgrounds are Rare or Epic, so save up if you're hunting one.</p>
    </div>
  </section>

  <!-- ======================= SETTINGS ======================= -->
  <section id="settings">
    <h2 class="sec">⚙️ Settings &amp; backup</h2>
    <p class="sec-sub">Five things live here — one of them matters a lot.</p>
    <div class="card">
      <div class="mock-row">
        <div class="phone">
          <div class="p-panel">
            <div class="p-title">⚙️ Settings</div>
            <div class="p-card">🏷️ Pet name <span class="muted">— 콩이 [Save]</span></div>
            <div class="p-card">🌐 Language · 언어<br/>
              <span style="display:inline-block; background:var(--mint); border:1.5px solid var(--mint-dark); border-radius:5px; padding:1px 6px; font-size:8.5px; margin-top:3px">🇬🇧 English</span>
              <span style="display:inline-block; border:1.5px solid var(--line); border-radius:5px; padding:1px 6px; font-size:8.5px">🇰🇷 한국어</span>
            </div>
            <div class="p-card">🔊 Sound <span class="muted">— effects on / off</span></div>
            <div class="p-card">💾 Save data <span class="muted">— export / import</span></div>
            <div class="p-card danger">🗑️ Start over <span class="muted">— reset everything</span></div>
          </div>
        </div>
        <div class="callouts">
          <ol>
            <li><span class="num">1</span><div><b>Pet name</b><span>Change it whenever you like, up to 8 characters.</span></div></li>
            <li><span class="num">2</span><div><b>Language · 언어</b><span>The game opens in English. Tap 한국어 to switch the whole interface — menus, questions, item names — instantly. Word meanings stay in Korean either way.</span></div></li>
            <li><span class="num">3</span><div><b>Sound</b><span>Turn the effects on or off.</span></div></li>
            <li><span class="num">4</span><div><b>Save data — important!</b><span>Tap <b>Export</b> to copy a code starting with <code>VP1.</code> and keep it somewhere safe. On a new phone, paste it into <b>Import</b> and everything continues.</span></div></li>
            <li><span class="num">5</span><div><b>Start over</b><span>Erases all progress. It asks twice, but it cannot be undone.</span></div></li>
          </ol>
        </div>
      </div>
      <div class="callout">
        💾 There are no accounts and no servers — your save lives only in your phone's browser. That's why the
        export code is the one thing worth backing up.
      </div>
    </div>
  </section>

  <!-- ======================= FAQ ======================= -->
  <section id="faq">
    <h2 class="sec">❓ FAQ</h2>
    <div class="card">
      <div class="grid2">
        <div>
          <div class="qa"><b>Can my pet die?</b><p>Never. There's no food and no hunger since v1.2. Skip a few weeks and your pet and level are untouched.</p></div>
          <div class="qa"><b>What do I lose if I miss days?</b><p>Only your streak is at risk, and you get two grace days a week. Levels, items and review history are always safe.</p></div>
          <div class="qa"><b>I finished today's cards but want more.</b><p>The button turns into <b>Practice</b>. You can review 10 learned words, with bonus XP for the first 10 cards a day.</p></div>
          <div class="qa"><b>Where did exam mode go?</b><p>Removed in v1.2. The two weekly grace days already cover exam weeks, and nothing but the streak was ever at stake.</p></div>
        </div>
        <div>
          <div class="qa"><b>How do I play in Korean?</b><p>Settings → 🌐 Language · 언어 → 한국어. You can switch back any time.</p></div>
          <div class="qa"><b>What if I get a new phone?</b><p>Settings → 💾 Export, copy the code, then Import it on the new phone.</p></div>
          <div class="qa"><b>Do I need internet?</b><p>Only for the first visit. After that it works offline, and you can add it to your home screen to use it like an app.</p></div>
          <div class="qa"><b>Does the gacha ever cost real money?</b><p>No. There is no way to spend money in this game, and there never will be.</p></div>
        </div>
      </div>
    </div>
  </section>

  <footer>
    🌱 Five minutes a day. That's how a pet — and English — grows.<br/>
    WordPet v1.2 · Hansol Teacher's English Class · https://hansol-t0581.github.io/wordpet/
  </footer>

</div>
</body>
</html>
"""


def main():
    html = HTML
    for key, svg in SPR.items():
        html = html.replace(f"@{key}@", svg)
    out = os.path.join(ROOT, "guide.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
