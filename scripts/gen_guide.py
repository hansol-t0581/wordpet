# Builds guide.html — the printable WordPet game guide booklet (A4, 8 pages).
# Sprites are rendered as SVG from the same pixel maps as js/ui/sprites.js.
# Usage: python3 scripts/gen_guide.py
# PDF:   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
#          --headless --print-to-pdf=wordpet-guide.pdf --no-pdf-header-footer guide.html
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

FACES = {  # happy face pixel coords (map units), same as drawFace() in sprites.js
    "baby": {"eyes": [(3, 4), (9, 4)], "mouth": (6, 6), "cheeks": [(2, 6), (10, 6)]},
    "teen": {"eyes": [(4, 7), (10, 7)], "mouth": (7, 9), "cheeks": [(3, 9), (11, 9)]},
    "adult": {"eyes": [(5, 9), (11, 9)], "mouth": (8, 11), "cheeks": [(4, 11), (12, 11)]},
}


def sprite_svg(grid, face=None, width_mm=None, cls=""):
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
    style = f' style="width:{width_mm}mm"' if width_mm else ""
    return (f'<svg class="sprite {cls}" viewBox="0 0 {cols} {rows}"{style} '
            f'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">{"".join(rects)}</svg>')


SPR_EGG = sprite_svg(EGG, width_mm=16)
SPR_EGG_BIG = sprite_svg(EGG, width_mm=26)
SPR_BABY = sprite_svg(BABY, FACES["baby"], width_mm=17)
SPR_TEEN = sprite_svg(TEEN, FACES["teen"], width_mm=20)
SPR_ADULT = sprite_svg(ADULT, FACES["adult"], width_mm=24)
SPR_ADULT_BIG = sprite_svg(ADULT, FACES["adult"], width_mm=34)
SPR_BABY_HOME = sprite_svg(BABY, FACES["baby"], width_mm=14)

HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<title>단어펫 게임 가이드북</title>
<style>
  :root {
    --bg: #f2f7ee; --card: #ffffff; --ink: #3b3648; --ink-soft: #7a748a;
    --line: #e3e0d8; --mint: #8fd9a8; --mint-dark: #5cb87f; --sky: #aee3f5;
    --sun: #f7d154; --coral: #f2777a; --pink: #f7a8b8; --blue: #5d9be8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: #fff; }
  body {
    color: var(--ink);
    font-family: "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", sans-serif;
    font-size: 10.5pt; line-height: 1.55;
  }
  @page { size: A4; margin: 0; }
  .page {
    width: 210mm; height: 297mm; padding: 13mm 14mm 11mm;
    page-break-after: always; position: relative; overflow: hidden;
    background: var(--bg); display: flex; flex-direction: column; gap: 4.5mm;
  }
  .page:last-child { page-break-after: auto; }

  /* shared */
  .card {
    background: var(--card); border: 0.6mm solid var(--line); border-radius: 4mm;
    padding: 4mm 5mm; box-shadow: 0 0.7mm 0 rgba(59,54,72,0.10);
  }
  h2.sec {
    font-size: 14pt; font-weight: 800; display: flex; align-items: center; gap: 2mm;
    margin-bottom: 1mm;
  }
  h3 { font-size: 11pt; font-weight: 800; margin-bottom: 1.5mm; }
  .muted { color: var(--ink-soft); }
  .small { font-size: 8.5pt; }
  .chip {
    display: inline-block; border: 0.5mm solid var(--line); border-radius: 99mm;
    background: #fff; padding: 0.5mm 3mm; font-size: 8.5pt; font-weight: 700;
  }
  .chip.mint { background: #e7f6ec; border-color: var(--mint-dark); }
  .chip.sun { background: #fdf3d0; border-color: #e0b73e; }
  .pill-num {
    display: inline-flex; width: 5.2mm; height: 5.2mm; border-radius: 50%;
    background: var(--coral); color: #fff; font-weight: 800; font-size: 9pt;
    align-items: center; justify-content: center; flex: none;
  }
  table { border-collapse: collapse; width: 100%; font-size: 9pt; }
  th, td { border: 0.4mm solid var(--line); padding: 1.4mm 2.5mm; text-align: left; }
  th { background: #eef4e9; font-size: 8.5pt; }
  .sprite { image-rendering: pixelated; display: block; }

  .foot {
    margin-top: auto; display: flex; justify-content: space-between; align-items: center;
    color: var(--ink-soft); font-size: 8pt; font-weight: 700;
    border-top: 0.4mm solid var(--line); padding-top: 2mm;
  }

  /* ---------- cover ---------- */
  .cover { align-items: center; justify-content: center; text-align: center; gap: 6mm; }
  .cover .stagebox {
    width: 120mm; border-radius: 6mm; border: 0.8mm solid var(--ink);
    background: linear-gradient(#aee3f5, #e8f8ee 75%, #a8dd9c 75%, #a8dd9c);
    padding: 12mm 0 6mm; display: flex; justify-content: center; align-items: flex-end; gap: 9mm;
  }
  .cover h1 { font-size: 34pt; font-weight: 900; letter-spacing: 1mm; }
  .cover .sub { font-size: 14pt; font-weight: 800; color: var(--ink-soft); }
  .updatebox { width: 130mm; text-align: left; }
  .updatebox li { margin-left: 6mm; margin-bottom: 1mm; }

  /* ---------- loop diagram ---------- */
  .loop { display: flex; align-items: stretch; gap: 2.5mm; }
  .loop .step {
    flex: 1; background: #fff; border: 0.6mm solid var(--line); border-radius: 3.5mm;
    padding: 3mm 2.5mm; text-align: center;
  }
  .loop .step .big { font-size: 16pt; }
  .loop .step b { display: block; font-size: 9.5pt; margin-top: 1mm; }
  .loop .step span { font-size: 8pt; color: var(--ink-soft); display: block; }
  .loop .arr { align-self: center; font-size: 13pt; font-weight: 900; color: var(--mint-dark); }

  .rulegrid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 3mm; }
  .rulegrid .card { padding: 3.5mm 4mm; }
  .rulegrid .card b { display: block; margin-bottom: 1mm; font-size: 10pt; }
  .rulegrid .card p { font-size: 8.6pt; color: var(--ink-soft); }

  /* ---------- phone mockups ---------- */
  .phone {
    width: 54mm; background: var(--bg); border: 0.9mm solid var(--ink);
    border-radius: 5mm; padding: 2.6mm; display: flex; flex-direction: column; gap: 2mm;
    flex: none;
  }
  .phone .m-top { display: flex; justify-content: space-between; align-items: center; }
  .phone .m-name { font-weight: 900; font-size: 9.5pt; }
  .phone .m-chip {
    border: 0.4mm solid var(--mint-dark); background: #e7f6ec; border-radius: 99mm;
    font-size: 6.4pt; font-weight: 800; padding: 0.2mm 1.8mm;
  }
  .phone .m-chip.gold { background: #fdf3d0; border-color: #e0b73e; }
  .phone .m-stage {
    border-radius: 3mm; background: linear-gradient(#aee3f5, #e8f8ee 78%, #a8dd9c 78%);
    display: flex; align-items: flex-end; justify-content: center; padding: 5mm 0 2.5mm;
  }
  .phone .m-card {
    background: #fff; border: 0.45mm solid var(--line); border-radius: 2.6mm;
    padding: 1.8mm 2.2mm; font-size: 7pt; font-weight: 700;
  }
  .m-meter { display: flex; align-items: center; gap: 1.5mm; }
  .m-bar { flex: 1; height: 2.6mm; border: 0.4mm solid var(--line); border-radius: 99mm; overflow: hidden; background: #eeece4; }
  .m-fill { height: 100%; width: 46%; background: linear-gradient(90deg, var(--sun), #f0a860); }
  .m-btn {
    background: var(--mint); border: 0.55mm solid var(--ink); border-radius: 3mm;
    text-align: center; font-weight: 900; font-size: 8.5pt; padding: 2.2mm 0; position: relative;
  }
  .m-btn.soft { background: #fdf3d0; font-size: 7.5pt; padding: 1.6mm 0; }
  .m-btn .m-badge {
    position: absolute; top: -1.8mm; right: -1.2mm; background: var(--coral); color: #fff;
    border-radius: 50%; width: 4.6mm; height: 4.6mm; font-size: 7pt; display: flex;
    align-items: center; justify-content: center; border: 0.4mm solid #fff;
  }
  .m-nav { display: flex; gap: 1mm; border-top: 0.4mm solid var(--line); padding-top: 1.4mm; }
  .m-nav div { flex: 1; text-align: center; font-size: 6.2pt; font-weight: 800; border-radius: 2mm; padding: 0.8mm 0; }
  .m-nav .on { background: #e7f6ec; }
  .m-opt {
    border: 0.5mm solid var(--ink); border-radius: 2.6mm; background: #fff;
    text-align: center; font-weight: 800; font-size: 8pt; padding: 1.6mm 0;
  }
  .m-opt.ok { background: var(--mint); border-color: var(--mint-dark); }
  .m-opt.no { background: #fbdcdc; border-color: var(--coral); }
  .m-tile-row { display: flex; gap: 1.2mm; justify-content: center; }
  .m-slot { width: 5mm; height: 5.6mm; border: 0.45mm dashed var(--ink-soft); border-radius: 1.5mm;
    background: #fff; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 8pt; }
  .m-slot.f { border-style: solid; background: #e7f6ec; }
  .m-tile { width: 5.6mm; height: 6mm; border: 0.5mm solid var(--ink); border-radius: 1.6mm;
    background: #fdf3d0; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 8.5pt; }
  .m-tile.used { opacity: 0.35; }

  .callouts { display: flex; gap: 5mm; align-items: flex-start; }
  .callouts ol { list-style: none; display: flex; flex-direction: column; gap: 2.2mm; }
  .callouts li { display: flex; gap: 2.5mm; align-items: flex-start; font-size: 9.2pt; }
  .callouts li b { display: block; }
  .callouts li span { color: var(--ink-soft); font-size: 8.4pt; display: block; }

  .navmap { display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm; }
  .navmap .dest { display: flex; gap: 2.6mm; align-items: flex-start; background: #fff;
    border: 0.5mm solid var(--line); border-radius: 3mm; padding: 2.6mm 3mm; }
  .navmap .dest .ic { font-size: 13pt; }
  .navmap .dest b { font-size: 9.5pt; display: block; }
  .navmap .dest span { font-size: 8.2pt; color: var(--ink-soft); }

  .fmt-grid { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 3mm; }
  .fmt { background: #fff; border: 0.5mm solid var(--line); border-radius: 3mm; padding: 2.6mm; }
  .fmt h4 { font-size: 8.8pt; margin-bottom: 1.6mm; }
  .fmt .tag { font-size: 6.8pt; color: var(--ink-soft); font-weight: 700; display: block; margin-bottom: 1.6mm; }
  .fmt .mini { display: flex; flex-direction: column; gap: 1.1mm; }
  .fmt .q { text-align: center; font-weight: 900; font-size: 10pt; padding: 1mm 0; }
  .fmt .o { border: 0.4mm solid var(--ink); border-radius: 2mm; text-align: center;
    font-size: 7.2pt; font-weight: 700; padding: 0.9mm 0; background: #fff; }
  .fmt .o.ok { background: var(--mint); }

  .evo { display: flex; align-items: flex-end; justify-content: space-between; padding: 0 4mm; }
  .evo .st { text-align: center; display: flex; flex-direction: column; align-items: center; gap: 1.5mm; }
  .evo .st b { font-size: 9.5pt; }
  .evo .st span { font-size: 7.8pt; color: var(--ink-soft); }
  .evo .arr { font-size: 14pt; font-weight: 900; color: var(--mint-dark); padding-bottom: 8mm; }

  .srs-line { display: flex; align-items: center; gap: 1.6mm; justify-content: center; margin: 2mm 0 1mm; }
  .srs-line .d { border: 0.5mm solid var(--mint-dark); background: #e7f6ec; border-radius: 99mm;
    padding: 0.8mm 3mm; font-weight: 800; font-size: 8.5pt; }
  .srs-line .a { color: var(--mint-dark); font-weight: 900; }

  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; align-items: start; }
  .qa { margin-bottom: 2.4mm; }
  .qa b { display: block; font-size: 9.6pt; }
  .qa p { font-size: 8.8pt; color: var(--ink-soft); }
</style>
</head>
<body>

<!-- ======================= 1. COVER ======================= -->
<section class="page cover">
  <div>
    <div class="sub">한솔 선생님의 영어 교실 🌱</div>
    <h1>🥚 단어펫 가이드북</h1>
    <div class="sub">영어 단어를 공부하면 자라는 나만의 펫 — 게임 완전 정복!</div>
  </div>
  <div class="stagebox">
    @SPR_EGG_BIG@ @SPR_BABY@ @SPR_TEEN@ @SPR_ADULT_BIG@
  </div>
  <div>
    <span class="chip mint">과금 없음</span>
    <span class="chip mint">광고 없음</span>
    <span class="chip mint">회원가입 없음</span>
    <span class="chip sun">데이터는 내 폰 안에만</span>
  </div>
  <div class="card updatebox">
    <h3>🆕 v1.1 새 소식</h3>
    <ul class="small">
      <li><b>먹이 시스템이 사라졌어요!</b> 이제 먹이 주기, 배고픔 걱정 없이 <b>오직 매일 공부</b>로만 펫이 자라요. 며칠 쉬어도 잃는 것이 하나도 없어요.</li>
      <li><b>English UI 지원</b> — 설정에서 한국어 ↔ English를 바꿀 수 있어요.</li>
    </ul>
  </div>
  <div class="muted" style="font-weight:700">
    https://hansol-t0581.github.io/wordpet/<br/>
    <span class="small">홈 화면에 추가하면 앱처럼, 오프라인에서도 돼요 (v1.1 · 2026)</span>
  </div>
</section>

<!-- ======================= 2. CORE LOOP ======================= -->
<section class="page">
  <h2 class="sec">🎮 한눈에 보는 단어펫</h2>
  <div class="card">
    <h3>매일의 순환 — 이게 게임의 전부예요</h3>
    <div class="loop">
      <div class="step"><div class="big">📚</div><b>1. 매일 학습</b><span>복습 최대 10장<br/>+ 새 단어 5장</span></div>
      <div class="arr">→</div>
      <div class="step"><div class="big">⭐</div><b>2. 경험치 획득</b><span>정답을 맞혀야만<br/>XP를 얻어요</span></div>
      <div class="arr">→</div>
      <div class="step"><div class="big">🐣</div><b>3. 펫 성장·진화</b><span>알 → 아기 →<br/>청소년 → 어른</span></div>
      <div class="arr">→</div>
      <div class="step"><div class="big">🎁</div><b>4. 코인·꾸미기</b><span>뽑기와 마일스톤으로<br/>펫을 꾸며요</span></div>
    </div>
  </div>
  <div class="rulegrid">
    <div class="card"><b>📖 성장은 오직 학습으로만</b><p>경험치는 문제를 맞혀야만 얻어요. 기다리거나 코인을 써서 성장할 수 없어요. 펫의 레벨 = 내가 공부한 양이에요.</p></div>
    <div class="card"><b>💚 펫은 절대 죽지 않아요</b><p>먹이도, 배고픔도 없어요 (v1.1). 방학 내내 쉬다 와도 펫은 그대로 반겨 줘요. 부담 없이 다시 시작하면 돼요.</p></div>
    <div class="card"><b>📋 모든 규칙은 공개</b><p>뽑기 확률, 마일스톤 조건, 경험치 표까지 전부 게임 안에서 볼 수 있어요. 숨겨진 규칙이 없어요.</p></div>
  </div>
  <div class="card">
    <h3>🆚 무엇이 달라졌나요? (v1.0 → v1.1)</h3>
    <table>
      <tr><th style="width:30mm"></th><th>이전 (v1.0)</th><th>지금 (v1.1)</th></tr>
      <tr><td><b>먹이 주기</b></td><td>8시간마다 먹이가 쌓이고, 먹이를 줘야 포만감 유지</td><td><b>삭제!</b> 먹이·포만감·잠들기 모두 사라졌어요</td></tr>
      <tr><td><b>펫의 기분</b></td><td>배고프면 시무룩, 오래 굶으면 잠듦</td><td>공부한 날엔 😊 행복, 아니면 🙂 평범 — 그게 전부</td></tr>
      <tr><td><b>세션 보상</b></td><td>경험치 + 코인 + 먹이</td><td>경험치 + 코인 + 스트릭</td></tr>
      <tr><td><b>UI 언어</b></td><td>한국어만</td><td>한국어 + English (설정에서 변경)</td></tr>
    </table>
  </div>
  <div class="card">
    <h3>⭐ 경험치(XP) 규칙 — 전부 공개!</h3>
    <table>
      <tr><th>하는 일</th><th>얻는 XP</th><th>비고</th></tr>
      <tr><td>오늘의 카드를 <b>한 번에 정답</b></td><td><b>+10 XP</b></td><td>가장 큰 보상!</td></tr>
      <tr><td>틀렸다가 <b>다시 나왔을 때 정답</b></td><td><b>+5 XP</b></td><td>틀린 카드는 같은 세션에서 다시 나와요</td></tr>
      <tr><td><b>연습 모드</b> 정답</td><td><b>+5 XP</b></td><td>하루 10장까지만 XP (그 뒤로는 연습만)</td></tr>
      <tr><td>기다리기 / 코인 쓰기 / 뽑기</td><td>0 XP</td><td>공부 말고는 어떤 것도 XP를 주지 않아요</td></tr>
    </table>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1</span><span>2</span></div>
</section>

<!-- ======================= 3. HOME + NAV ======================= -->
<section class="page">
  <h2 class="sec">🏠 홈 화면 — 펫과 만나는 곳</h2>
  <div class="card">
    <div class="callouts">
      <div class="phone">
        <div class="m-top">
          <span class="m-name">콩이 <span class="m-chip">아기 Lv.1</span></span>
          <span><span class="m-chip gold">🪙 45</span> <span class="m-chip gold">🔥 1일</span></span>
        </div>
        <div class="m-stage">@SPR_BABY_HOME@</div>
        <div class="m-card m-meter"><span>Lv 1</span><div class="m-bar"><div class="m-fill"></div></div><span>46/100</span></div>
        <div class="m-btn">📚 학습하기<span class="m-badge">5</span></div>
        <div class="m-nav"><div class="on">🏠<br/>홈</div><div>👒<br/>컬렉션</div><div>🎰<br/>뽑기</div><div>⚙️<br/>설정</div></div>
      </div>
      <ol>
        <li><span class="pill-num">1</span><div><b>펫 이름 · 단계 칩</b><span>지금 단계(알/아기/청소년/어른)와 레벨이 보여요. 이름은 설정에서 바꿔요.</span></div></li>
        <li><span class="pill-num">2</span><div><b>🪙 코인 · 🔥 스트릭</b><span>모은 코인과 연속 학습 일수예요. 화면 어디서나 위쪽에 보여요.</span></div></li>
        <li><span class="pill-num">3</span><div><b>펫 마당</b><span>펫을 톡 치면 폴짝 뛰며 말을 걸어요. 공부한 날엔 표정이 더 밝아요. 배경은 컬렉션에서 바꿔요.</span></div></li>
        <li><span class="pill-num">4</span><div><b>경험치 바</b><span>다음 레벨까지 얼마나 남았는지 보여요. 오직 학습으로만 차요.</span></div></li>
        <li><span class="pill-num">5</span><div><b>학습하기 버튼</b><span>오늘의 학습 세션으로 들어가요. 빨간 배지 숫자 = 오늘 풀 카드 수. 오늘 할 일을 다 마치면 「복습 연습」으로 바뀌어요.</span></div></li>
      </ol>
    </div>
  </div>
  <div class="card">
    <h3>🧭 아래 메뉴 — 어디로 이어질까요?</h3>
    <div class="navmap">
      <div class="dest"><span class="ic">🏠</span><div><b>홈</b><span>펫과 인사하고, 오늘의 학습을 시작하는 기본 화면이에요.</span></div></div>
      <div class="dest"><span class="ic">👒</span><div><b>컬렉션</b><span>모은 아이템을 입히고 벗기는 옷장이에요. 마일스톤 목표표와 배경 바꾸기도 여기에 있어요.</span></div></div>
      <div class="dest"><span class="ic">🎰</span><div><b>뽑기</b><span>코인 100개로 캡슐 하나! 꾸미기 아이템만 나오고, 확률표가 전부 공개돼 있어요.</span></div></div>
      <div class="dest"><span class="ic">⚙️</span><div><b>설정</b><span>펫 이름 · 언어(한국어/English) · 시험 기간 모드 · 소리 · 저장 백업 · 초기화.</span></div></div>
    </div>
    <p class="small muted" style="margin-top:2mm">📚 학습하기를 누르면 <b>전체 화면 학습 세션</b>이 열려요 (아래 메뉴는 잠시 숨겨져요). 끝나면 요약 화면을 거쳐 홈으로 돌아와요.</p>
  </div>
  <div class="card">
    <h3>✨ 이런 화면도 만나요</h3>
    <table>
      <tr><th style="width:34mm">화면</th><th>언제 · 무엇</th></tr>
      <tr><td><b>🥚 알 발견 (첫 실행)</b></td><td>처음 접속하면 알에게 이름을 지어 줘요 (나중에 설정에서 변경 가능).</td></tr>
      <tr><td><b>🐣 진화 축하</b></td><td>단계가 바뀌는 순간 전체 화면으로 축하해 줘요.</td></tr>
      <tr><td><b>🎁 새 아이템 배너</b></td><td>마일스톤을 달성하면 화면 위에 알림이 떠요. 컬렉션에서 착용!</td></tr>
      <tr><td><b>🌱 오랜만이에요 알림</b></td><td>오랜만에 접속하면 그동안 쌓인 대기 코인을 알려 줘요.</td></tr>
    </table>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1</span><span>3</span></div>
</section>

<!-- ======================= 4. STUDY SESSION ======================= -->
<section class="page">
  <h2 class="sec">📚 학습 세션 — 하루 5분이면 충분해요</h2>
  <div class="card">
    <h3>오늘의 덱은 이렇게 만들어져요</h3>
    <p class="small">① <b>복습 카드</b>(오늘까지 복습할 때가 된 단어)를 먼저 최대 10장 → ② 남는 자리에 <b>새 단어</b>를 하루 최대 5장 채워요. ③ 둘 다 없으면 <b>연습 모드</b>: 이미 배운 단어 중 10장을 무작위로 복습해요 (보너스 XP는 하루 10장까지).</p>
    <p class="small muted" style="margin-top:1.5mm">새 단어는 문제 전에 <b>소개 카드</b>(단어 + 뜻 + 예문)를 먼저 보여 줘요. 「외웠어요!」를 누르면 바로 문제가 나와요.</p>
  </div>
  <div class="card">
    <h3>문제는 4가지 — 단어가 익숙해질수록 어려워져요</h3>
    <div class="fmt-grid">
      <div class="fmt">
        <h4>① 뜻 고르기</h4><span class="tag">영어 → 한국어 · 새 단어부터</span>
        <div class="mini"><div class="q">borrow</div><div class="o">가르치다</div><div class="o ok">빌리다 ✓</div><div class="o">배우다</div></div>
      </div>
      <div class="fmt">
        <h4>② 단어 고르기</h4><span class="tag">한국어 → 영어 · 조금 익숙해지면</span>
        <div class="mini"><div class="q">빌리다</div><div class="o">teach</div><div class="o ok">borrow ✓</div><div class="o">learn</div></div>
      </div>
      <div class="fmt">
        <h4>③ 글자 타일</h4><span class="tag">스펠링 완성 · 3번 이상 맞힌 단어</span>
        <div class="mini">
          <div class="q" style="font-size:8.5pt">빌리다</div>
          <div class="m-tile-row"><div class="m-slot f">b</div><div class="m-slot f">o</div><div class="m-slot"></div><div class="m-slot"></div><div class="m-slot"></div><div class="m-slot"></div></div>
          <div class="m-tile-row"><div class="m-tile used">b</div><div class="m-tile">r</div><div class="m-tile">w</div><div class="m-tile used">o</div><div class="m-tile">k</div></div>
        </div>
      </div>
      <div class="fmt">
        <h4>④ 문장 빈칸</h4><span class="tag">문맥으로 익히기 · 익숙한 단어</span>
        <div class="mini">
          <div class="q" style="font-size:8pt">Can I ___ your pencil?</div>
          <div class="o ok">borrow ✓</div><div class="o">teach</div>
        </div>
      </div>
    </div>
  </div>
  <div class="two-col">
    <div class="card">
      <h3>세션 규칙</h3>
      <ul class="small" style="margin-left:5mm; display:flex; flex-direction:column; gap:1.2mm">
        <li><b>틀리면 그 카드는 잠시 후 다시 나와요.</b> 다시 맞히면 +5 XP — 포기하지 않으면 돼요.</li>
        <li>중간에 <b>✕로 그만둬도</b> 그때까지 얻은 XP는 저장돼요.</li>
        <li>선택지는 매일 바뀌지만, 같은 날에는 같은 문제가 나와요 (친구와 비교해 보세요!).</li>
        <li>답을 틀리면 <b>정답을 보여 주고</b> 넘어가요. 천천히 읽어 두세요.</li>
      </ul>
    </div>
    <div class="card">
      <h3>세션 끝 — 요약 화면</h3>
      <div class="phone" style="width:100%; border-width:0.5mm; background:#fff">
        <div style="text-align:center; font-weight:900; font-size:10pt">🎉 오늘의 학습 완료!</div>
        <div style="display:flex; gap:1.6mm; text-align:center">
          <div class="m-card" style="flex:1"><b style="color:var(--mint-dark); font-size:10pt">+50</b><br/>경험치</div>
          <div class="m-card" style="flex:1"><b style="color:var(--mint-dark); font-size:10pt">+15</b><br/>🪙 코인</div>
          <div class="m-card" style="flex:1"><b style="color:var(--mint-dark); font-size:10pt">1일</b><br/>🔥 연속 학습</div>
        </div>
        <div class="m-btn soft">홈으로</div>
      </div>
      <p class="small muted" style="margin-top:1.6mm">코인은 <b>세션 완료 +10, 정답 1개당 +1</b>. 오늘의 첫 세션을 끝내면 스트릭이 +1 돼요.</p>
    </div>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1</span><span>4</span></div>
</section>

<!-- ======================= 5. GROWTH ======================= -->
<section class="page">
  <h2 class="sec">🐣 성장 시스템 — 공부한 만큼만 자라요</h2>
  <div class="card">
    <h3>진화 단계</h3>
    <div class="evo">
      <div class="st">@SPR_EGG@<b>알</b><span>Lv.0 · 시작</span></div>
      <div class="arr">→</div>
      <div class="st">@SPR_BABY@<b>아기</b><span>Lv.1–4 · 50 XP에 부화!</span></div>
      <div class="arr">→</div>
      <div class="st">@SPR_TEEN@<b>청소년</b><span>Lv.5–9</span></div>
      <div class="arr">→</div>
      <div class="st">@SPR_ADULT@<b>어른</b><span>Lv.10 (최고 단계)</span></div>
    </div>
  </div>
  <div class="two-col">
    <div class="card">
      <h3>레벨업에 필요한 경험치</h3>
      <table>
        <tr><th>레벨</th><th>다음 레벨까지</th><th>누적</th></tr>
        <tr><td>Lv.0 → 1 (부화)</td><td>50 XP</td><td>50</td></tr>
        <tr><td>Lv.1 → 2</td><td>100 XP</td><td>150</td></tr>
        <tr><td>Lv.2 → 3</td><td>140 XP</td><td>290</td></tr>
        <tr><td>Lv.3 → 4</td><td>180 XP</td><td>470</td></tr>
        <tr><td>Lv.4 → 5 (청소년!)</td><td>220 XP</td><td>690</td></tr>
        <tr><td>… 매 레벨 +40씩 증가</td><td>…</td><td>…</td></tr>
        <tr><td>Lv.9 → 10 (어른!)</td><td>420 XP</td><td><b>2,390</b></td></tr>
      </table>
      <p class="small muted" style="margin-top:1.6mm">하루 100 XP(10장 한 번에 정답)씩이면 약 한 달이면 어른이 돼요.</p>
    </div>
    <div class="card">
      <h3>펫의 기분 (v1.1)</h3>
      <p class="small">이제 기분은 딱 두 가지 — 관리할 게 없어요.</p>
      <table style="margin-top:1.6mm">
        <tr><th>기분</th><th>언제?</th></tr>
        <tr><td>😊 <b>행복</b></td><td>오늘 학습 세션을 완료한 날</td></tr>
        <tr><td>🙂 <b>평범</b></td><td>아직 오늘 공부를 안 한 날</td></tr>
      </table>
      <p class="small muted" style="margin-top:1.6mm">굶기, 시무룩, 잠들기는 모두 사라졌어요. 오래 쉬다 와도 펫도 레벨도 <b>그대로</b>예요.</p>
    </div>
  </div>
  <div class="card">
    <h3>🧠 복습 간격 — 단어펫이 똑똑한 이유 (간격 반복)</h3>
    <p class="small">단어를 맞힐 때마다 그 단어의 다음 복습일이 <b>점점 멀어져요</b>. 잊어버릴 때쯤 딱 다시 나오게 하는 과학적인 암기법이에요.</p>
    <div class="srs-line">
      <span class="d">내일</span><span class="a">→</span><span class="d">3일 뒤</span><span class="a">→</span><span class="d">8일 뒤</span><span class="a">→</span><span class="d">20일 뒤</span><span class="a">→</span><span class="d">…</span><span class="a">→</span><span class="d">최대 180일</span>
    </div>
    <p class="small muted">틀리면 그 단어는 <b>내일부터 다시</b> 시작해요. 자주 틀리는 단어는 더 자주 나와요 — 그게 정상이에요! 그래서 <b>매일 조금씩</b>이 몰아서 하기보다 훨씬 강력해요.</p>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1</span><span>5</span></div>
</section>

<!-- ======================= 6. STREAK + MILESTONES ======================= -->
<section class="page">
  <h2 class="sec">🔥 스트릭 · 시험 모드 · 마일스톤</h2>
  <div class="two-col">
    <div class="card">
      <h3>🔥 연속 학습 (스트릭)</h3>
      <ul class="small" style="margin-left:5mm; display:flex; flex-direction:column; gap:1.2mm">
        <li>하루의 <b>첫 세션을 완료</b>하면 스트릭 +1.</li>
        <li><b>주 2회 유예</b>: 일주일(월–일)에 2번까지는 빼먹어도 스트릭이 안 끊겨요. 주말을 쉬어도 괜찮다는 뜻!</li>
        <li>끊겨도 <b>최고 기록은 남고</b>, 잔소리도 없어요. 다시 시작하면 돼요.</li>
      </ul>
    </div>
    <div class="card">
      <h3>📝 시험 기간 모드</h3>
      <ul class="small" style="margin-left:5mm; display:flex; flex-direction:column; gap:1.2mm">
        <li>설정에서 날짜를 고르면 <b>그날까지 스트릭이 보호</b>돼요 (최대 2주).</li>
        <li>시험 공부에 집중하는 동안 유예 토큰도 쓰지 않아요.</li>
        <li>기간이 지나면 자동으로 풀려요.</li>
      </ul>
    </div>
  </div>
  <div class="card">
    <h3>🏅 마일스톤 보상 — 확률 없이, 조건만 채우면 무조건!</h3>
    <table>
      <tr><th style="width:32mm">아이템</th><th>얻는 조건</th><th style="width:32mm">아이템</th><th>얻는 조건</th></tr>
      <tr><td>🏷️ 이름표</td><td>알에서 부화하기 (50 XP)</td><td>👑 왕관</td><td>정답 500개 달성</td></tr>
      <tr><td>🧣 목도리</td><td>7일 연속 학습</td><td>🎒 가방</td><td>청소년기 도달 (Lv.5)</td></tr>
      <tr><td>🧢 모자</td><td>30일 연속 학습</td><td>🥇 금메달</td><td>어른 도달 (Lv.10)</td></tr>
      <tr><td>👓 안경</td><td>정답 100개 달성</td><td>✏️ 연필</td><td>첫 문장 빈칸 세션 완료</td></tr>
    </table>
    <p class="small muted" style="margin-top:1.6mm">컬렉션 화면에 이 표가 항상 보여요 — 다음 목표를 미리 알고 도전할 수 있어요. 달성하면 🎁 배너가 뜨고, 컬렉션에서 바로 착용!</p>
  </div>
  <div class="card">
    <h3>👒 컬렉션 화면 사용법</h3>
    <div class="navmap">
      <div class="dest"><span class="ic">🏅</span><div><b>마일스톤 보상</b><span>위 8종. 잠긴 칸에는 조건이 적혀 있어요. 얻은 아이템은 탭해서 입히고/벗겨요.</span></div></div>
      <div class="dest"><span class="ic">🎰</span><div><b>캡슐 아이템</b><span>뽑기에서 나온 아이템 11종. 아직 없는 건 ??? 로 보여요.</span></div></div>
      <div class="dest"><span class="ic">🖼️</span><div><b>배경</b><span>기본 풀밭 + 바닷가/벚꽃/우주. 탭하면 홈 마당이 바뀌어요.</span></div></div>
      <div class="dest"><span class="ic">🧢</span><div><b>부위별 슬롯</b><span>머리·얼굴·목·몸·손에 하나씩 — 같은 부위 아이템은 서로 바꿔 착용돼요.</span></div></div>
    </div>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1</span><span>6</span></div>
</section>

<!-- ======================= 7. COINS + GACHA ======================= -->
<section class="page">
  <h2 class="sec">🪙 코인과 뽑기 — 꾸미기 전용이에요</h2>
  <div class="card">
    <h3>코인은 이렇게 모여요 (성장과는 무관!)</h3>
    <table>
      <tr><th>방법</th><th>코인</th><th>비고</th></tr>
      <tr><td>📚 학습 세션 완료</td><td><b>+10</b></td><td>매 세션</td></tr>
      <tr><td>✅ 정답 1개마다</td><td><b>+1</b></td><td>세션 보상에 합산</td></tr>
      <tr><td>⏰ 그냥 기다리기 (대기 보상)</td><td><b>시간당 +2</b></td><td>접속할 때 정산, 한 번에 최대 100 (약 2일치), 최대 14일까지</td></tr>
    </table>
    <p class="small muted" style="margin-top:1.6mm">코인으로는 <b>꾸미기만</b> 할 수 있어요. 경험치나 복습 일정은 절대 살 수 없어요.</p>
  </div>
  <div class="two-col">
    <div class="card">
      <h3>🎰 캡슐 뽑기</h3>
      <ul class="small" style="margin-left:5mm; display:flex; flex-direction:column; gap:1.2mm">
        <li>1회 <b>100 코인</b>. 꾸미기 아이템만 나와요.</li>
        <li>이미 가진 아이템이 나오면 <b>30 코인 환급</b>.</li>
        <li>확률과 전체 아이템 목록이 <b>화면에 그대로 공개</b>돼 있어요 — 아래 표와 똑같아요.</li>
      </ul>
      <table style="margin-top:2mm">
        <tr><th>등급</th><th>확률</th><th>아이템</th></tr>
        <tr><td><b>일반</b></td><td>60%</td><td>🎀 리본 · 🎀 나비넥타이 · 🌸 꽃 · 🍀 네잎클로버</td></tr>
        <tr><td style="color:var(--blue)"><b>레어</b></td><td>30%</td><td>👒 밀짚모자 · 🕶️ 선글라스 · 🎈 풍선 · 🏖️ 바닷가 배경</td></tr>
        <tr><td style="color:#9b59b6"><b>에픽</b></td><td>10%</td><td>🦸 망토 · 🌸 벚꽃 배경 · 🌌 우주 배경</td></tr>
      </table>
    </div>
    <div class="card" style="display:flex; flex-direction:column; align-items:center; gap:2mm">
      <h3 style="align-self:flex-start">뽑기 화면</h3>
      <div class="phone" style="width:44mm">
        <div class="m-top"><span class="m-name" style="font-size:8pt">🎰 캡슐 뽑기</span><span class="m-chip gold">🪙 145</span></div>
        <div class="m-card" style="text-align:center; padding:3mm 0; font-size:12pt">🔴 🟡 🔵 🟢 🟣</div>
        <div class="m-btn" style="font-size:7.5pt">캡슐 뽑기 (100 🪙)</div>
        <div class="m-card" style="font-size:6.4pt">📋 확률과 아이템 (전부 공개!)<br/><span class="muted">일반 60% · 레어 30% · 에픽 10%</span></div>
      </div>
      <p class="small muted">코인이 100개 미만이면 버튼이 잠겨요. 결과 창에서 새 아이템인지, 중복 환급인지 바로 알려 줘요.</p>
    </div>
  </div>
  <div class="card">
    <h3>💡 현명한 코인 사용 팁</h3>
    <p class="small">매일 공부(+10~20)와 대기 보상(하루 최대 +48)을 합치면 <b>2~3일에 한 번</b>은 뽑을 수 있어요. 배경 3종은 레어·에픽에만 있으니, 배경을 노린다면 코인을 모아 두세요!</p>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1</span><span>7</span></div>
</section>

<!-- ======================= 8. SETTINGS + FAQ ======================= -->
<section class="page">
  <h2 class="sec">⚙️ 설정 · 백업 · 자주 묻는 질문</h2>
  <div class="card">
    <div class="callouts">
      <div class="phone" style="width:47mm">
        <div class="m-name" style="font-size:8.5pt">⚙️ 설정</div>
        <div class="m-card">🏷️ 펫 이름 <span class="muted">— 콩이 [저장]</span></div>
        <div class="m-card">🌐 언어 · Language<br/>
          <span style="display:inline-block; background:var(--mint); border:0.4mm solid var(--mint-dark); border-radius:2mm; padding:0.4mm 2mm; font-size:6.5pt">🇰🇷 한국어</span>
          <span style="display:inline-block; border:0.4mm solid var(--line); border-radius:2mm; padding:0.4mm 2mm; font-size:6.5pt">🇬🇧 English</span></div>
        <div class="m-card">📝 시험 기간 모드 <span class="muted">— 날짜 선택 [설정]</span></div>
        <div class="m-card">🔊 소리 <span class="muted">— 효과음 켜짐/꺼짐</span></div>
        <div class="m-card">💾 저장 데이터 <span class="muted">— 내보내기 / 가져오기</span></div>
        <div class="m-card" style="border-color:var(--coral)">🗑️ 처음부터 시작 <span class="muted">— 전체 초기화</span></div>
      </div>
      <ol>
        <li><span class="pill-num">1</span><div><b>펫 이름</b><span>언제든 바꿀 수 있어요 (8글자까지).</span></div></li>
        <li><span class="pill-num">2</span><div><b>언어 · Language</b><span>한국어 ↔ English 즉시 전환! 메뉴, 문제 안내, 아이템 이름까지 전부 바뀌어요. 단어 카드의 뜻은 그대로 한국어예요.</span></div></li>
        <li><span class="pill-num">3</span><div><b>시험 기간 모드</b><span>시험 끝나는 날을 고르면 그동안 스트릭 보호 (최대 2주).</span></div></li>
        <li><span class="pill-num">4</span><div><b>소리</b><span>효과음을 켜고 꺼요.</span></div></li>
        <li><span class="pill-num">5</span><div><b>저장 데이터 (중요!)</b><span>「내보내기」로 VP1.으로 시작하는 코드를 복사해 메모장에 보관하세요. 폰을 바꿀 때 「가져오기」에 붙여넣으면 그대로 이어져요.</span></div></li>
        <li><span class="pill-num">6</span><div><b>전체 초기화</b><span>모든 진행이 사라져요 — 두 번 눌러야 실행되지만, 되돌릴 수 없으니 조심!</span></div></li>
      </ol>
    </div>
  </div>
  <div class="card">
    <h3>❓ 자주 묻는 질문</h3>
    <div class="two-col">
      <div>
        <div class="qa"><b>Q. 펫이 죽을 수도 있나요?</b><p>아니요, 절대요. 먹이도 배고픔도 없어요 (v1.1). 몇 주를 쉬어도 펫과 레벨은 그대로예요.</p></div>
        <div class="qa"><b>Q. 며칠 못 하면 뭘 잃나요?</b><p>스트릭만 위험해요 — 주 2회 유예가 있고, 시험 모드로 지킬 수 있어요. 레벨·아이템·복습 기록은 안전해요.</p></div>
        <div class="qa"><b>Q. 오늘 할 걸 다 했는데 더 하고 싶어요.</b><p>학습 버튼이 「복습 연습」으로 바뀌어요. 배운 단어 10장을 다시 풀 수 있고, 하루 10장까지는 보너스 XP도 줘요.</p></div>
      </div>
      <div>
        <div class="qa"><b>Q. 영어로 바꾸려면?</b><p>설정 → 🌐 언어 · Language → English. 언제든 다시 한국어로 돌아올 수 있어요.</p></div>
        <div class="qa"><b>Q. 폰을 바꾸면?</b><p>설정 → 💾 내보내기로 코드를 복사해 두고, 새 폰에서 가져오기에 붙여넣으세요.</p></div>
        <div class="qa"><b>Q. 인터넷이 없어도 되나요?</b><p>네! 한 번 접속한 뒤에는 오프라인에서도 돌아가요. 홈 화면에 추가하면 앱처럼 쓸 수 있어요.</p></div>
      </div>
    </div>
  </div>
  <div class="card" style="text-align:center">
    <b>🌱 하루 5분, 매일 조금씩.</b> <span class="muted small">펫도, 영어 실력도 그렇게 자라요.</span><br/>
    <span class="small" style="font-weight:800">https://hansol-t0581.github.io/wordpet/</span>
  </div>
  <div class="foot"><span>단어펫 가이드북 v1.1 · 한솔 선생님의 영어 교실</span><span>8</span></div>
</section>

</body>
</html>
"""


def main():
    html = (HTML
            .replace("@SPR_EGG_BIG@", SPR_EGG_BIG)
            .replace("@SPR_EGG@", SPR_EGG)
            .replace("@SPR_BABY_HOME@", SPR_BABY_HOME)
            .replace("@SPR_BABY@", SPR_BABY)
            .replace("@SPR_TEEN@", SPR_TEEN)
            .replace("@SPR_ADULT_BIG@", SPR_ADULT_BIG)
            .replace("@SPR_ADULT@", SPR_ADULT))
    out = os.path.join(ROOT, "guide.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
