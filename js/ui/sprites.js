// Pixel-art sprite data. The pet has exactly one view: a three-quarter turn
// toward screen-right. Walking left mirrors it — there is no separate side or
// back art.
//
// The species is one creature across four stages: an egg, then a fluffball
// chick with ear tufts and a brown facial disc, then a fledgling that stands up
// and grows a neck, then an adult built like a chocobo — small crested head on
// a long neck, deep round body carried high on long legs, fan tail. The tufts
// become the crest, the disc shrinks to a bandit mask, and the lavender
// underside carries through. Nothing is drawn from scratch per stage; that is
// what makes the progression read as growth rather than three species.
//
// The bodies are generated, not hand-picked: design/tools/gen_pet_sprites.py
// shades each blob's own surface with a light from up/right/front and quantizes
// to the ramps below. Edit that script and paste its output here rather than
// nudging pixels — the shading describes the pet's own form, not a fixed sun,
// which is why mirroring the sprite to walk left stays honest. A hand-keyed
// light would appear to jump across the sky every time the pet turned around.
//
// Sprites are string maps: each char is a palette key, "." is transparent.
// Faces are drawn programmatically per mood so one body map serves all moods.

export const PALETTE = {
  K: "#3b3648", // outline
  m: "#fffdf5", // plumage crown light
  H: "#f7f1e0", // plumage highlight
  G: "#e9dcc0", // plumage main (cream)
  g: "#c8b899", // plumage shade
  d: "#9b8b73", // plumage deep shade (far side / underside)
  V: "#e7e1f2", // underside light (lavender)
  U: "#c9bedd", // underside main
  u: "#a294bd", // underside shade
  E: "#a8896a", // mask/crest light (brown)
  N: "#8a6d4f", // mask/crest main
  n: "#634d38", // mask/crest deep shade
  W: "#fdfdf6", // egg white
  w: "#e8e4d8", // egg shade
  v: "#d3cec0", // egg deep shade
  X: "#ffffff", // egg highlight / claws / pure white
  L: "#5cb85c", // leaf
  l: "#7ed07e", // leaf light
  P: "#f7a8b8", // pink
  p: "#e98ca0", // pink shade
  R: "#e85d5d", // red
  r: "#c74848", // red shade
  Y: "#f7d154", // yellow/gold (beak, talons)
  y: "#e0b73e", // gold shade
  B: "#5d9be8", // blue
  b: "#4a7fc4", // blue shade
  O: "#f0a35e", // orange/straw
  o: "#d18944", // straw shade
  D: "#2a2633", // dark (sunglasses)
  S: "#c9c2b8", // silver/gray
};

/** Buffer pixels per map pixel. 2 gives the face room to land on half-pixels. */
export const BUF = 2;

/**
 * Accessory maps are drawn at this many map pixels per accessory pixel. The pet
 * art is authored on a grid twice as fine as the accessories, so drawing them
 * 1:1 would render every hat at half size; this keeps them exactly as they were
 * without redrawing sixteen items on the finer grid.
 */
const ACC_ZOOM = 2;

// ---- Pet body maps (three-quarter, facing screen-right) ----

const EGG = [
  "........................",
  "........................",
  "...........KK...........",
  ".........KKXXKK.........",
  "........KWXXXXXK........",
  ".......KWWXXXXXXK.......",
  "......KwWWXXXXXXXK......",
  ".....KwwWWXXXXXXXK......",
  ".....KwwWWXXXXXXXXK.....",
  "....KvwwWWWXXXXXXXXK....",
  "....KvwwWWWXXXXXXXXK....",
  "...KvvwwWWWXXXXXXXXK....",
  "...KvvwwwWWWXXXXXXXXK...",
  "...KvvwwwWWWWXXXXXXXK...",
  "..KvvvwwwWWWWXXXXXXXK...",
  "..KvvvvwwwWWWWXXXXXXK...",
  "..KvvvvwwwwWWWWXXXXXXK..",
  "..KvvvvvwwwWWWWWWXXXXK..",
  "..KvvvvvwwwwWWWWWWWWWK..",
  "..KvvvvvvwwwwWWWWWWWWK..",
  "..KvvvvvvvwwwwwWWWWWK...",
  "...KvvvvvvvwwwwwwWWWK...",
  "...KvvvvvvvvwwwwwwwwK...",
  "....KvvvvvvvvvwwwwwK....",
  "....KvvvvvvvvvvvvvK.....",
  ".....KKvvvvvvvvvvK......",
  ".......KKKvvvKKKK.......",
  "..........KKK...........",
];

const BABY = [
  "..KKK.................KKKK..",
  "..KNEK...............KEEEK..",
  "..KnEEK.............KNEEK...",
  "...KNEEK...........KNEEEK...",
  "...KnNEEK.........KNEEEK....",
  "....KnNEK........KNEEEEK....",
  "....KnNEGKKKKKKKKmNEEEK.....",
  "....KnGHHHHmmmEEEEmmEEK.....",
  ".....KGHHHHEEEEEEEEEEmK.....",
  "....KGGHHHEEEEEEEEEEEEK.....",
  "...KGGGHHEEEEEEEEEEEEEEK....",
  "..KgGGGHHEEEEEEEEEEEEEEK....",
  ".KggGGGHHEEEEEEEEEEEEEEmK...",
  ".KggGGGGHEEEEEEEEEEEEEEmK...",
  ".KgggGGGHEEEEEEEEEEEEEEmmK..",
  ".KgggGGGGEEEEEEEEEEEEEEmmK..",
  "KgggggGGGGEEEEEEEEEEEEmmmK..",
  "KgggggGGGGNEEEEEEEEEEEmmmK..",
  "KggggggGGGGGEEEEEEEEmmmmmK..",
  ".KggggggGGGGGHHEEHHHmmmmmK..",
  ".KgggggguUUUUUVVVVVHHHHHK...",
  ".KggguuuuuUUUUUVVVVVVHHHK...",
  "..KnnuuuuuuUUUUUUVVVVNNNK...",
  "..KnnnuuuuuuuUUUUUUUNNNK....",
  "...KnnnuuuuuuuUUUUUUNnK.....",
  "....KKnuuuuuuuuuuUUUnK......",
  "......KuuuuuuuuuuuuKK.......",
  ".......KKKuuuuuuKKK.........",
  "..........KKKKKK............",
  "............................",
];

const TEEN = [
  "...........KKKKKK...............",
  "...........KnEEEEK..............",
  ".........KKEnNEEHHKK............",
  ".........KNNEEGHHmmmKKK.........",
  ".........KnnNGGHHmmmmmmK........",
  "..........KKgGGHHmmmmmmmK.......",
  "............KGGHHEEEEEEmK.......",
  "...........KgGGEEEEEEEEEK.......",
  "...........KggGNEEEEEEEEEK......",
  "...........KggGNNEEEEEEEmK......",
  "...........KgggGNEEEEEEEmK......",
  "...........KggggGGNEEEHHHK......",
  "............KggggGGGHHHHK.......",
  "............KgggggGGGGHHK.......",
  ".............KggggggGGGK........",
  "..............KggggggKK.........",
  ".............KgGHHHgK...........",
  ".............KGGHHHmK...........",
  ".KKKK........KGGHHmmK...........",
  "KUVVK.......KgGHHHmmK...........",
  "KuUVVK...KKKmGGHHHmK............",
  "KuUVVmKKKHHHmGGHHmmmK...........",
  "KuUVmHgGGHHHmmmGHHmmmK..........",
  ".KgGHgGGGHHHmmmmmmmHmmK.........",
  ".KggggGGGHHHHmmmmHHHHHmK........",
  "..KggggGGGHHHmmmHHHHHHHmK.......",
  "..KggggGGGHHHHmGHHHHHHHmK.......",
  "...KgggGGGGHHHHGGHHHHHHHK.......",
  "...KggggGGGGHHHGGGGHHHHHK.......",
  "...KgggggGUUUVVGGGGGGGGGK.......",
  "...KgggguuUUUUVgGGGGGGGmK.......",
  "....KguuuuuUUUUgggGGGGGHK.......",
  "....KguuuuuuUUUggggggGVK........",
  ".....KuuuuuuuuUUgggggVUK........",
  "......KuuuuuuuuuUUgUUKK.........",
  ".......KKuuuuuuuuuuUK...........",
  ".........KKuuuuuuKKK............",
  "...........KKKKKK...............",
];

const ADULT = [
  "................K.KKKK..............",
  "...............KEKNNEEK.............",
  "...............KNEENEEEKK...........",
  "..............K.KnNEEEGHHKKKK.......",
  ".............KEKEEnNEgGHmmmmmK......",
  ".............KnNNNEEnGGHEEEEEmK.....",
  "..............KKKnnNggGEEEEEEEK.....",
  ".................KKnggNNEEEEEEK.....",
  "...................KggNNEEEEEEK.....",
  "....................KggNNEEEEEK.....",
  "....................KgggGGGHHHK.....",
  ".....................KgggGGGGHK.....",
  ".....................KgggggGKK......",
  "......................KggggK........",
  "...K.................KGHHHK.........",
  ".KKmKK...............KGHHHK.........",
  ".KUVVK..............KHmHHK..........",
  "KUuVVVK............KGGHmmK..........",
  "KuUUVVK............KGHHHmK..........",
  "KuuUVmmK..........KGHHHHK...........",
  "KVuUUHmK.........KGGHHHHK...........",
  "KUVUGHmmK.KKKKKKKGGHHHHHK...........",
  "KUUuGGHmGKHHHmmmmgGHHHHK............",
  "KuUHGGHGGHHHHmmmmmGGHHHK............",
  "KdgGgGgGGHHHHmmmmmmGGHHK............",
  "KdggGggGGHHHHmmmmmmHHHHmK...........",
  ".KdggggGGGHHHHmmmmHHHHHHmK..........",
  ".KddgggGGGHHHHmmmHHHHHHHHK..........",
  "..KggggGGGGHHHHmGGHHHHHHHmK.........",
  "...KggggGGGHHHHHGGGGHHHHHmK.........",
  "...KgggggGGGHHHHGGGGGHHHHmK.........",
  "...KgggggGGGGHHHGGGGGGGGGmK.........",
  "...KggggguUUUUUVgGGGGGGGGmK.........",
  "....KgguuuuUUUUUgggGGGGGGK..........",
  "....KguuuuuuuUUUggggggggHK..........",
  ".....KuuuuuuuuUUUggggggVK...........",
  "......KuuuuuuuuuUUdgggUK............",
  ".......KuuuuuuuuuuUUUUK.............",
  "........KKuuuuuuuuuuKK..............",
  "..........KKKKKKKKKK................",
  "....................................",
];

// Legs are drawn procedurally so the walk cycle is a pair of offsets rather than
// a second set of body maps. The near leg is the bigger one and plants in front
// of the body; the far leg is smaller, darker and tucks behind it. They grow
// with the creature: the chick has talons barely clearing its fluff, the adult
// stands on a chocobo's legs — feathered thigh, scaled shank, three toes.

const BABY_LEG_NEAR = [
  "..KKK..",
  ".KYYYK.",
  "KYYYYYK",
  "KXKyKXK",
];
const BABY_LEG_FAR = [
  ".KKK.",
  "KyyyK",
  "KXKyK",
];

const TEEN_LEG_NEAR = [
  "..KKK..",
  "..KGK..",
  "..KYK..",
  "..KYK..",
  ".KYYYK.",
  "KYYYYYK",
  "KXKyKXK",
];
const TEEN_LEG_FAR = [
  ".KKK.",
  ".KgK.",
  ".KyK.",
  ".KyK.",
  "KyyyK",
  "KXKyK",
];

const ADULT_LEG_NEAR = [
  ".KKKKK.",
  "KGGGGGK",
  "KGGGGGK",
  "KgGGGHK",
  "KgGGGHK",
  ".KGGHK.",
  "..KYK..",
  "..KYK..",
  "..KYK..",
  "..KYK..",
  "..KYK..",
  ".KYYYK.",
  "KYYYYYK",
  "KYyYyYK",
  "KXKyKXK",
];
const ADULT_LEG_FAR = [
  ".KKKK.",
  "KgggGK",
  "KgggGK",
  "KggggK",
  ".KggK.",
  "..KyK.",
  "..KyK.",
  "..KyK.",
  "..KyK.",
  "..KyK.",
  ".KyyK.",
  "KyyyyK",
  "KyyyyK",
  "KXKyKK",
];

// ---- Stage definitions ----
//
// All coordinates are map-pixel units, x measured to the centre of the feature.
// `eyeFar`/`eyeNear` and their scales come from projecting the eyes off the head
// blob at 18 degrees of head turn and 28 degrees of eye separation. The
// counter-intuitive part is deliberate: on a round head the NEAR eye is the one
// that wraps toward the silhouette and compresses (`nearScale`), while the FAR
// eye sits near the centre at full width, with the turned-away cheek opening up
// behind it. That asymmetry is most of what sells the turn.
//
// Feature sizes (`eyeW`, `beakW`, ...) are fractions of each stage's head
// radius rather than fixed pixel counts, because the head shrinks against the
// body as the pet grows — a fixed eye would swallow the adult's skull. The
// falloff is deliberate: the chick is nearly all eyes, the adult is not.
//
// `scale` is identical across stages on purpose: one pixel grid for the whole
// species. Growth comes from the maps getting bigger, not from zooming.

export const STAGES = {
  egg: {
    scale: 2.5,
    map: EGG,
    face: null, // eggs have no face
    feet: [], // and nothing to walk on
    anchors: { head: [11.8, 8], face: [12, 13], neck: [12, 22], body: [4, 16], held: [21, 20] },
  },
  baby: {
    scale: 2.5,
    map: BABY,
    face: {
      eyeFar: [10.98, 13.0], eyeNear: [22.41, 13.0], farScale: 0.98, nearScale: 0.69,
      eyeW: 5.12, eyeH: 5.38,
      beak: [17.16, 18.38], beakW: 5.38, beakH: 5.12,
      cheek: 3.84, cheekFar: [7.39, 17.35], cheekNear: [23.42, 17.35],
    },
    legs: { near: BABY_LEG_NEAR, far: BABY_LEG_FAR },
    feet: [[16.5, 27], [9.5, 26.5]],
    stride: 1.2,
    anchors: { head: [13, 8], face: [16.4, 13.4], neck: [13, 19], body: [3, 17], held: [24, 20] },
  },
  teen: {
    scale: 2.5,
    map: TEEN,
    face: {
      eyeFar: [17.12, 8.6], eyeNear: [23.72, 8.6], farScale: 0.98, nearScale: 0.69,
      eyeW: 2.52, eyeH: 2.64,
      beak: [20.69, 11.71], beakW: 3.11, beakH: 2.96,
      cheek: 2.22, cheekFar: [15.04, 11.12], cheekNear: [24.31, 11.12],
    },
    legs: { near: TEEN_LEG_NEAR, far: TEEN_LEG_FAR },
    feet: [[18, 35], [11, 34]],
    stride: 2,
    anchors: { head: [18.4, 8], face: [19.8, 8.8], neck: [17, 17], body: [4, 28], held: [26, 26] },
  },
  adult: {
    scale: 2.5,
    map: ADULT,
    face: {
      eyeFar: [24.59, 7.6], eyeNear: [29.77, 7.6], farScale: 0.98, nearScale: 0.69,
      eyeW: 1.74, eyeH: 1.83,
      beak: [27.39, 10.04], beakW: 2.44, beakH: 2.32,
      cheek: 1.74, cheekFar: [22.97, 9.57], cheekNear: [30.23, 9.57],
    },
    legs: { near: ADULT_LEG_NEAR, far: ADULT_LEG_FAR },
    feet: [[20, 36], [12.5, 35]],
    stride: 2.6,
    anchors: { head: [25.6, 7], face: [26.6, 7.6], neck: [22, 18], body: [6, 30], held: [30, 28] },
  },
};

// ---- Accessory maps (drawn centered-x on their anchor) ----
//
// Eyewear is cut for the turn: the far lens keeps its width, the near one is
// narrower because it wraps around the head. Everything else reads the same at
// any angle and is drawn flat.

export const ACCESSORIES = {
  hat: { map: ["..RRR..", ".RRRRR.", "RRRRRRR", "..rrr.."], dx: 0, dy: -3 },
  crown: { map: ["Y.Y.Y", "YYYYY", "yYYYy"], dx: 0, dy: -3 },
  ribbon: { map: ["P.p.P", "PPpPP", "P.p.P"], dx: 3, dy: -2 },
  strawhat: { map: ["...OOO...", "...OOO...", "OOOoooOOO"], dx: 0, dy: -3 },
  flower: { map: [".P.", "PYP", ".P."], dx: 4, dy: -2 },
  glasses: { map: ["KKKK...KKK", "KXXK...KXK", "KKKK...KKK"], dx: 0, dy: -1 },
  sunglasses: { map: ["KKKKKKKKKK", "KDDDKKKDDK", ".DDD....D."], dx: 0, dy: -1 },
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
 * Draw the face for a mood. Coordinates are map-pixel units; blink draws closed
 * eyes regardless of mood. Stages without a face (the egg) no-op.
 *
 * Every rect is snapped to whole buffer pixels: the projected eye positions
 * don't land on tidy fractions, and an unsnapped fillRect would antialias the
 * face into a smudge.
 */
export function drawFace(ctx, stage, x, y, scale, mood, blink) {
  const f = STAGES[stage].face;
  if (!f) return;
  const s = scale;
  const px = (cx, cy, w, h, color) => {
    const x0 = Math.round(x + cx * s);
    const y0 = Math.round(y + cy * s);
    const x1 = Math.round(x + (cx + w) * s);
    const y1 = Math.round(y + (cy + h) * s);
    ctx.fillStyle = color;
    ctx.fillRect(x0, y0, Math.max(1, x1 - x0), Math.max(1, y1 - y0));
  };

  const lid = Math.max(0.5, f.eyeH * 0.2);
  for (const [key, sc] of [["eyeFar", f.farScale], ["eyeNear", f.nearScale]]) {
    const [ex, ey] = f[key];
    const w = f.eyeW * sc; // the turn compresses the near eye toward the edge
    const h = f.eyeH;
    if (blink) {
      px(ex - w / 2, ey, w, lid, PALETTE.K); // closed lid line
    } else if (mood === "happy") {
      // ^ ^ arc eyes
      px(ex - w / 2, ey + h * 0.22, w * 0.34, lid, PALETTE.K);
      px(ex - w * 0.17, ey - h * 0.08, w * 0.34, lid, PALETTE.K);
      px(ex + w * 0.16, ey + h * 0.22, w * 0.34, lid, PALETTE.K);
    } else {
      px(ex - w / 2, ey - h / 2, w, h, PALETTE.K);
      px(ex + w * 0.04, ey - h * 0.32, w * 0.36, h * 0.32, PALETTE.X); // glint
    }
  }

  // Beak — a gold wedge on the head's turn axis, tapering to a tip that drifts
  // toward the side the pet is facing. Stepping it in rows keeps the taper on
  // the pixel grid instead of letting a path antialias it.
  const [bx, by] = f.beak;
  const bw = f.beakW;
  const bh = f.beakH;
  const wedge = (top, rows, height) => {
    for (let i = 0; i < rows; i++) {
      const t = i / rows;
      const w = bw * (1 - 0.72 * t);
      px(bx + bw * 0.1 * t - w / 2, top + t * height, w, height / rows + 0.08,
        t > 0.55 ? PALETTE.y : PALETTE.Y);
    }
  };
  if (mood === "happy") {
    wedge(by - bh * 0.5, 3, bh * 0.42); // upper mandible, lifted
    px(bx - bw * 0.28, by - bh * 0.06, bw * 0.5, bh * 0.16, "#8c4a4a"); // open gap
    wedge(by + bh * 0.14, 2, bh * 0.3); // lower mandible
  } else {
    wedge(by - bh * 0.5, 4, bh * 0.86);
  }

  const ch = f.cheek;
  px(f.cheekFar[0] - ch / 2, f.cheekFar[1], ch * 0.8, ch * 0.62, "rgba(247,168,184,0.75)");
  px(f.cheekNear[0] - ch / 2, f.cheekNear[1], ch, ch * 0.62, "rgba(247,168,184,0.75)");
}

/** Where the pet's feet meet the floor, in map-pixel units from the body top. */
export function groundRow(stage) {
  const st = STAGES[stage];
  let g = st.map.length;
  for (const [, fy] of st.feet) g = Math.max(g, fy + st.legs.near.length);
  return g;
}

/** Body width/height in map-pixel units (feet included). */
export function stageSize(stage) {
  return { w: STAGES[stage].map[0].length, h: groundRow(stage) };
}

/**
 * Render a pet into an offscreen canvas at BUF pixels per map pixel. The scene
 * then blits it at whatever depth scale it likes, so perspective scaling never
 * has to land on integer pixel sizes.
 *
 * Returns { canvas, footX, footY } where foot* is the floor contact point in
 * buffer pixels, i.e. what the scene positions.
 */
const bufCache = { canvas: null, ctx: null, w: 0, h: 0 };
const PAD = { x: 20, top: 24, bottom: 8 }; // room for hats, balloons, capes

export function renderPetBuffer({ stage, flip, mood, blink, walk, equipped, items }) {
  const st = STAGES[stage];
  const size = stageSize(stage);
  const w = (size.w + PAD.x * 2) * BUF;
  const h = (size.h + PAD.top + PAD.bottom) * BUF;

  if (!bufCache.canvas) {
    bufCache.canvas = document.createElement("canvas");
    bufCache.ctx = bufCache.canvas.getContext("2d");
  }
  if (bufCache.w !== w || bufCache.h !== h) {
    bufCache.canvas.width = w;
    bufCache.canvas.height = h;
    bufCache.w = w;
    bufCache.h = h;
  }
  const ctx = bufCache.ctx;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, w, h);
  ctx.imageSmoothingEnabled = false;

  // Mirroring the right-facing view is what gives us left-facing for free.
  if (flip) ctx.setTransform(-1, 0, 0, 1, w, 0);

  const ox = PAD.x * BUF; // body origin inside the buffer
  const oy = PAD.top * BUF;

  // A half-turn of the walk phase separates the legs, which reads as a stride.
  // Stride is per-stage: the adult's legs are long enough that the chick's
  // shuffle would look like it was wading.
  const step = (i) => {
    if (!walk) return [0, 0];
    const ph = walk.phase + (i === 0 ? 0 : Math.PI);
    const k = st.stride ?? 2;
    return [Math.cos(ph) * k, -Math.max(0, Math.sin(ph)) * k * 1.33];
  };
  const foot = (i, map) => {
    const [dx, dy] = step(i);
    drawMap(
      ctx, map,
      Math.round(ox + (st.feet[i][0] - map[0].length / 2 + dx) * BUF),
      Math.round(oy + (st.feet[i][1] + dy) * BUF),
      BUF,
    );
  };

  if (st.feet.length) foot(1, st.legs.far); // far leg tucks behind the body
  const bob = walk ? Math.round(Math.abs(Math.sin(walk.phase)) * -2) : 0;
  drawMap(ctx, st.map, ox, oy + bob * BUF, BUF);
  drawFace(ctx, stage, ox, oy + bob * BUF, BUF, mood, blink);
  if (st.feet.length) foot(0, st.legs.near); // near leg plants in front of it

  // Equipped accessories, back-to-front so a hat lands over the head outline.
  const order = { body: 0, neck: 1, head: 2, face: 3, held: 4 };
  const wear = (equipped || [])
    .filter((id) => items[id] && items[id].slot !== "background" && ACCESSORIES[id])
    .sort((a, b) => (order[items[a].slot] ?? 9) - (order[items[b].slot] ?? 9));
  for (const id of wear) {
    const acc = ACCESSORIES[id];
    const anchor = st.anchors[items[id].slot];
    if (!anchor) continue;
    const accW = acc.map[0].length * ACC_ZOOM; // accessory px -> map px
    const ax = Math.round(ox + (anchor[0] - accW / 2 + acc.dx * ACC_ZOOM) * BUF);
    const ay = Math.round(oy + (anchor[1] + acc.dy * ACC_ZOOM + bob) * BUF);
    drawMap(ctx, acc.map, ax, ay, BUF * ACC_ZOOM);
  }

  ctx.setTransform(1, 0, 0, 1, 0, 0);
  return {
    canvas: bufCache.canvas,
    footX: flip ? w - (PAD.x + size.w / 2) * BUF : (PAD.x + size.w / 2) * BUF,
    footY: (PAD.top + size.h) * BUF,
  };
}
