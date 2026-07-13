// Pixel-art sprite data. Sprites are string maps: each char is a palette key,
// "." is transparent. Faces are drawn programmatically per mood so one body
// map serves all five moods.

export const PALETTE = {
  K: "#3b3648", // outline
  G: "#8fd9a8", // body main (mint)
  g: "#6fbf8c", // body shade
  H: "#aee8c2", // body highlight
  W: "#fdfdf6", // egg white
  w: "#e8e4d8", // egg shade
  L: "#5cb85c", // leaf
  l: "#7ed07e", // leaf light
  P: "#f7a8b8", // pink
  p: "#e98ca0", // pink shade
  R: "#e85d5d", // red
  r: "#c74848", // red shade
  Y: "#f7d154", // yellow/gold
  y: "#e0b73e", // gold shade
  B: "#5d9be8", // blue
  b: "#4a7fc4", // blue shade
  O: "#f0a35e", // orange/straw
  o: "#d18944", // straw shade
  N: "#8a6d4f", // brown
  D: "#2a2633", // dark (sunglasses)
  S: "#c9c2b8", // silver/gray
  X: "#ffffff", // pure white
};

// ---- Pet body maps ----

const EGG = [
  "....KKKK....",
  "...KWWWWK...",
  "..KWWWWWWK..",
  ".KWWGWWWWWK.",
  ".KWWWWWWGWK.",
  "KWWWWWWWWWWK",
  "KWGWWWWWWWWK",
  "KWWWWWGWWWWK",
  "KWWWWWWWWWWK",
  ".KWWGWWWWWK.",
  ".KwWWWWWGwK.",
  "..KwwWWwwK..",
  "...KKKKKK...",
];

const BABY = [
  "...KKKKKKK...",
  "..KGGGGGGGK..",
  ".KGHGGGGGGGK.",
  ".KGGGGGGGGGK.",
  "KGGGGGGGGGGGK",
  "KGGGGGGGGGGGK",
  "KGGGGGGGGGGGK",
  ".KGGGGGGGGgK.",
  "..KGGGGGGgK..",
  "...KKKKKKK...",
  "..KgK...KgK..",
  "...K.....K...",
];

const TEEN = [
  ".......KK......",
  "......KLlK.....",
  ".....KLLLLK....",
  "......KLK......",
  "....KKKKKKK....",
  "...KGGGGGGGK...",
  "..KGHGGGGGGGK..",
  ".KGGGGGGGGGGGK.",
  ".KGGGGGGGGGGGK.",
  "KGGGGGGGGGGGGGK",
  "KGGGGGGGGGGGGGK",
  "KGGGGGGGGGGGGGK",
  ".KGGGGGGGGGGgK.",
  "..KGGGGGGGGgK..",
  "...KKKKKKKKK...",
  "...KgK...KgK...",
  "....K.....K....",
];

const ADULT = [
  "........KK.......",
  ".......KLlK......",
  "...KK.KLLLLK.KK..",
  "..KGgK.KLK.KgGK..",
  ".KGGgK.....KgGGK.",
  ".KGGKKKKKKKKKGGK.",
  ".KGKGGGGGGGGGKGK.",
  "..KGHGGGGGGGGGK..",
  ".KGGGGGGGGGGGGGK.",
  ".KGGGGGGGGGGGGGK.",
  "KGGGGGGGGGGGGGGGK",
  "KGGGGGGGGGGGGGGGK",
  "KGGGGGGGGGGGGGGGK",
  "KGGGGGGGGGGGGGGGK",
  ".KGGGGGGGGGGGGgK.",
  "..KGGGGGGGGGGgK..",
  "...KKKKKKKKKKK...",
  "...KgK.....KgK...",
  "....K.......K....",
];

// Per-stage metadata: body map, draw scale, face position (map pixel coords),
// and accessory anchors (map pixel coords, x = center).
export const STAGES = {
  egg: {
    map: EGG,
    scale: 4,
    face: null, // eggs have no face
    anchors: { head: [6, 0], face: [6, 6], neck: [6, 11], body: [2, 7], held: [11, 10] },
  },
  baby: {
    map: BABY,
    scale: 5,
    face: { eyeL: [3, 4], eyeR: [9, 4], mouth: [6, 6], cheekL: [2, 6], cheekR: [10, 6] },
    anchors: { head: [6, 0], face: [6, 4], neck: [6, 8], body: [1, 5], held: [12, 9] },
  },
  teen: {
    map: TEEN,
    scale: 5,
    face: { eyeL: [4, 7], eyeR: [10, 7], mouth: [7, 9], cheekL: [3, 9], cheekR: [11, 9] },
    anchors: { head: [7, 4], face: [7, 7], neck: [7, 12], body: [1, 9], held: [14, 14] },
  },
  adult: {
    map: ADULT,
    scale: 5,
    face: { eyeL: [5, 9], eyeR: [11, 9], mouth: [8, 11], cheekL: [4, 11], cheekR: [12, 11] },
    anchors: { head: [8, 5], face: [8, 9], neck: [8, 15], body: [1, 11], held: [15, 16] },
  },
};

// ---- Accessory maps (drawn centered-x on their anchor) ----

export const ACCESSORIES = {
  hat: { map: ["..RRR..", ".RRRRR.", "RRRRRRR", "..rrr.."], dx: 0, dy: -3 },
  crown: { map: ["Y.Y.Y", "YYYYY", "yYYYy"], dx: 0, dy: -3 },
  ribbon: { map: ["P.p.P", "PPpPP", "P.p.P"], dx: 3, dy: -2 },
  strawhat: { map: ["...OOO...", "...OOO...", "OOOoooOOO"], dx: 0, dy: -3 },
  flower: { map: [".P.", "PYP", ".P."], dx: 4, dy: -2 },
  glasses: { map: ["KKK.KKK", "KXK.KXK", "KKK.KKK"], dx: 0, dy: -1 },
  sunglasses: { map: ["KKKKKKK", "KDDKDDK", ".DD.DD."], dx: 0, dy: -1 },
  scarf: { map: ["RRRRRRR", "rRrRrRr", "..rR...", "..Rr..."], dx: 0, dy: 0 },
  nametag: { map: ["S.S", "YYY", "YXY"], dx: 3, dy: -1 },
  bowtie: { map: ["R.R", "RRR", "R.R"], dx: 0, dy: 0 },
  goldmedal: { map: [".R.", ".R.", "YYY", "YyY"], dx: 0, dy: 0 },
  backpack: { map: [".BB.", "BBBB", "BbBb", "BBBB", ".bb."], dx: -1, dy: 0 },
  cape: { map: ["RRRR", "RRRR", "rRRr", "RRRR", "rrrr"], dx: -1, dy: 1 },
  pencil: { map: [".P.", ".Y.", ".Y.", ".Y.", ".N.", ".K."], dx: 0, dy: -4 },
  clover: { map: ["L.L", ".l.", "L.L", ".N."], dx: 0, dy: -3 },
  balloon: { map: [".PPP.", "PPPPP", "PPpPP", ".PpP.", "..p..", "..S..", "..S..", "..S.."], dx: 1, dy: -9 },
};

// ---- Sprite drawing ----

/** Draw a pixel map onto ctx at (x, y) with a given pixel scale. */
export function drawMap(ctx, map, x, y, scale, palette = PALETTE) {
  for (let row = 0; row < map.length; row++) {
    const line = map[row];
    for (let col = 0; col < line.length; col++) {
      const key = line[col];
      if (key === ".") continue;
      const color = palette[key];
      if (!color) continue;
      ctx.fillStyle = color;
      ctx.fillRect(x + col * scale, y + row * scale, scale, scale);
    }
  }
}

/**
 * Draw the face for a mood. Coordinates are map-pixel units; blink draws
 * closed eyes regardless of mood.
 */
export function drawFace(ctx, stage, x, y, mood, blink) {
  const meta = STAGES[stage];
  if (!meta.face) return;
  const s = meta.scale;
  const f = meta.face;
  const px = (cx, cy, w, h, color) => {
    ctx.fillStyle = color;
    ctx.fillRect(x + cx * s, y + cy * s, w * s, h * s);
  };

  const closed = blink || mood === "sleeping";
  for (const [ex, ey] of [[f.eyeL[0], f.eyeL[1]], [f.eyeR[0], f.eyeR[1]]]) {
    if (closed) {
      px(ex - 0.5, ey + 0.5, 2, 0.5, PALETTE.K); // closed lid line
    } else if (mood === "sleepy" || mood === "wilted") {
      px(ex - 0.5, ey, 2, 0.5, PALETTE.K); // droopy lid
      px(ex - 0.5, ey + 0.5, 2, 1, PALETTE.K);
    } else if (mood === "happy") {
      // ^ ^ arc eyes
      px(ex - 0.5, ey + 0.5, 0.5, 0.5, PALETTE.K);
      px(ex, ey, 1, 0.5, PALETTE.K);
      px(ex + 1, ey + 0.5, 0.5, 0.5, PALETTE.K);
    } else {
      px(ex - 0.5, ey, 2, 2, PALETTE.K);
      px(ex + 0.5, ey + 0.25, 0.75, 0.75, PALETTE.X); // glint
    }
  }

  const [mx, my] = f.mouth;
  if (mood === "happy") {
    px(mx - 1, my, 2.5, 0.5, PALETTE.K);
    px(mx - 0.5, my + 0.5, 1.5, 0.75, "#d96a6a");
  } else if (mood === "wilted") {
    px(mx - 1, my + 0.5, 2.5, 0.5, PALETTE.K); // flat sad
    px(mx - 1.25, my + 1, 0.5, 0.5, PALETTE.K);
    px(mx + 1.25, my + 1, 0.5, 0.5, PALETTE.K);
  } else if (mood === "sleeping") {
    px(mx - 0.5, my + 0.5, 1, 0.5, PALETTE.K); // tiny o
  } else {
    px(mx - 0.5, my, 1.5, 0.5, PALETTE.K);
  }

  if (mood === "happy" || mood === "okay") {
    px(f.cheekL[0] - 0.5, f.cheekL[1], 1.5, 1, "rgba(247,168,184,0.75)");
    px(f.cheekR[0] - 0.5, f.cheekR[1], 1.5, 1, "rgba(247,168,184,0.75)");
  }
}

/** Leaf blanket drawn over a sleeping/dormant pet's lower body. */
export function drawLeafBlanket(ctx, x, y, widthPx, scale) {
  const cols = Math.ceil(widthPx / scale);
  for (let col = -1; col <= cols; col++) {
    ctx.fillStyle = col % 2 ? PALETTE.L : PALETTE.l;
    ctx.fillRect(x + col * scale, y, scale, scale * 2);
    ctx.fillStyle = PALETTE.L;
    ctx.fillRect(x + col * scale + scale * 0.25, y + scale * 2, scale * 0.5, scale * 0.5);
  }
}

/** Width/height of a stage's body in canvas units. */
export function stageSize(stage) {
  const meta = STAGES[stage];
  return {
    w: meta.map[0].length * meta.scale,
    h: meta.map.length * meta.scale,
  };
}
