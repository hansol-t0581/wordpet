// Canvas scene renderer: a 2.5D "belt scroll" stage in the arcade beat-'em-up
// tradition — a painted backdrop above the horizon, and below it a floor belt
// receding to a vanishing point that the pet can walk around in depth. The
// camera never moves: the belt is the whole world, not a scrolling strip.
//
// The scene is 320 logical units wide; its height follows the canvas element's
// aspect ratio, so the same code fills the full-bleed home stage and the small
// collection preview.
//
// Depth is the second axis. A point on the belt has a depth d in [0,1] — 0 at
// the far edge, 1 at the near edge — which drives both how big things are drawn
// (`scaleAt`) and how wide the belt is at that row (`spreadAt`). Everything on
// the belt (pet, props) is drawn far-to-near so nearer things overlap.

import { getState } from "../core/store.js";
import { stageForLevel } from "../game/pet.js";
import { STAGES, BUF, stageSize, renderPetBuffer } from "./sprites.js";
import { ITEMS } from "../game/items.js";

const VIEW_W = 320;
const VP_X = VIEW_W / 2; // vanishing point sits at the middle of the horizon

// Depth ramp. The far edge is ~62% scale — enough to read as distance without
// the pet turning into a smudge at the back of a small preview canvas.
const K_FAR = 0.62;
const K_NEAR = 1.12;
// Props are modelled at pet-ish proportions but want to read as scenery.
const PROP_SCALE = 1.7;
// Belt width at the far edge, as a fraction of its width at the near edge.
const SPREAD_FAR = 0.52;
// Scene units per second at the near edge — an amble, not a commute.
const WALK_SPEED = 22;

const scaleAt = (d) => K_FAR + (K_NEAR - K_FAR) * d;
const spreadAt = (d) => SPREAD_FAR + (1 - SPREAD_FAR) * d;

function mulberryish(i) {
  // cheap stable pseudo-random for star/flower placement
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

// Props live in belt space: u is -0.5..0.5 across the belt, d is depth.
// Scattering them by depth (rather than by screen y) is what keeps the
// perspective honest when the canvas changes shape.
const PROPS = {
  "bg-meadow": [
    { u: -0.42, d: 0.12, type: "flower", c: "#f7d154" },
    { u: 0.38, d: 0.2, type: "flower", c: "#fdfdf6" },
    { u: -0.3, d: 0.55, type: "flower", c: "#f7a8b8" },
    { u: 0.44, d: 0.66, type: "grass" },
    { u: -0.46, d: 0.86, type: "grass" },
    { u: 0.22, d: 0.95, type: "flower", c: "#f7d154" },
  ],
  "bg-sakura": [
    { u: -0.4, d: 0.14, type: "flower", c: "#f7b8cd" },
    { u: 0.36, d: 0.28, type: "flower", c: "#fdfdf6" },
    { u: -0.34, d: 0.6, type: "petal-pile" },
    { u: 0.42, d: 0.72, type: "flower", c: "#f7b8cd" },
    { u: -0.44, d: 0.92, type: "petal-pile" },
  ],
  "bg-beach": [
    { u: -0.38, d: 0.18, type: "shell" },
    { u: 0.4, d: 0.3, type: "starfish" },
    { u: -0.28, d: 0.62, type: "shell" },
    { u: 0.34, d: 0.8, type: "starfish" },
    { u: -0.45, d: 0.95, type: "shell" },
  ],
  "bg-space": [
    { u: -0.4, d: 0.16, type: "crystal" },
    { u: 0.34, d: 0.26, type: "rock" },
    { u: -0.3, d: 0.58, type: "rock" },
    { u: 0.42, d: 0.74, type: "crystal" },
    { u: -0.42, d: 0.9, type: "rock" },
  ],
};

const FLOOR = {
  "bg-meadow": { base: "#8ccf82", far: "#a8dd9c", line: "rgba(60,120,60,0.10)", fog: "#cfeeda" },
  "bg-sakura": { base: "#bfdfa8", far: "#d7ecc2", line: "rgba(120,110,90,0.09)", fog: "#ffe6ef" },
  "bg-beach": { base: "#eed7a2", far: "#f7e6c2", line: "rgba(170,130,70,0.09)", fog: "#d8f2fa" },
  "bg-space": { base: "#443f78", far: "#5b5794", line: "rgba(160,150,230,0.13)", fog: "#2b2752" },
};

const themeOf = (bg) => (FLOOR[bg] ? bg : "bg-meadow");

/** Backdrop above the horizon. Static by design — the camera never travels. */
function drawBackdrop(ctx, bg, t, horizonY) {
  const sky = ctx.createLinearGradient(0, 0, 0, horizonY);
  if (bg === "bg-space") {
    sky.addColorStop(0, "#191637");
    sky.addColorStop(1, "#3a3670");
  } else if (bg === "bg-sakura") {
    sky.addColorStop(0, "#ffd9e8");
    sky.addColorStop(1, "#fff3f0");
  } else if (bg === "bg-beach") {
    sky.addColorStop(0, "#8fd3f0");
    sky.addColorStop(1, "#d8f2fa");
  } else {
    sky.addColorStop(0, "#aee3f5");
    sky.addColorStop(1, "#e8f8ee");
  }
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, VIEW_W, horizonY);

  // Ornaments hang off the horizon rather than the canvas top, so they stay put
  // whether the scene is the tall home stage or the short collection preview.
  const hy = horizonY;

  if (bg === "bg-space") {
    for (let i = 0; i < 46; i++) {
      const x = mulberryish(i) * VIEW_W;
      const y = mulberryish(i + 100) * (hy - 4);
      const tw = 0.4 + 0.6 * Math.abs(Math.sin(t / 700 + i));
      ctx.fillStyle = `rgba(255,255,240,${tw})`;
      ctx.fillRect(x, y, i % 7 === 0 ? 3 : 2, i % 7 === 0 ? 3 : 2);
    }
    // ringed planet
    ctx.fillStyle = "#f0a35e";
    ctx.beginPath();
    ctx.arc(262, hy - 74, 17, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#ffd9a0";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(262, hy - 72, 28, 8, -0.25, 0, Math.PI * 2);
    ctx.stroke();
    // distant crater ridge along the horizon
    ctx.fillStyle = "#272350";
    ctx.beginPath();
    ctx.moveTo(0, hy);
    for (let i = 0; i <= 8; i++) {
      const x = (i / 8) * VIEW_W;
      ctx.lineTo(x, hy - 8 - mulberryish(i + 900) * 12);
    }
    ctx.lineTo(VIEW_W, hy);
    ctx.closePath();
    ctx.fill();
  } else if (bg === "bg-beach") {
    ctx.fillStyle = "#ffe08a";
    ctx.beginPath();
    ctx.arc(266, hy - 92, 20, 0, Math.PI * 2);
    ctx.fill();
    // The sea fills the band down to the horizon; the belt is the beach itself.
    const seaTop = Math.max(0, hy - 46);
    ctx.fillStyle = "#5db8dd";
    ctx.fillRect(0, seaTop, VIEW_W, hy - seaTop);
    ctx.fillStyle = "#7fcbe6";
    ctx.fillRect(0, seaTop, VIEW_W, 5);
    ctx.fillStyle = "rgba(255,255,255,0.65)";
    for (let i = 0; i < 5; i++) {
      const wx = ((t / 900 + i * 0.19) % 1) * (VIEW_W + 60) - 30;
      ctx.fillRect(wx, seaTop + 9 + i * 7, 22, 2);
    }
    // surf line where the sea meets the sand
    ctx.fillStyle = "rgba(255,255,255,0.8)";
    ctx.fillRect(0, hy - 3, VIEW_W, 3);
  } else if (bg === "bg-sakura") {
    // hedge runs the full horizon, then the tree plants in front of it
    ctx.fillStyle = "#a8cf94";
    for (let i = 0; i < 18; i++) {
      ctx.beginPath();
      ctx.arc(-10 + i * 20, hy - 2, 10 + mulberryish(i + 60) * 5, 0, Math.PI * 2);
      ctx.fill();
    }
    // tree rooted just behind the horizon
    const tx = 52;
    const ty = hy - 78;
    ctx.fillStyle = "#8a6d4f";
    ctx.fillRect(tx - 5, ty, 11, 78);
    ctx.fillRect(tx + 1, ty - 16, 9, 30);
    ctx.fillStyle = "#f7b8cd";
    for (const [bx, by, r] of [[tx, ty - 20, 26], [tx + 28, ty - 28, 22], [tx - 18, ty - 30, 20], [tx + 12, ty - 46, 24]]) {
      ctx.beginPath();
      ctx.arc(bx, by, r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = "#fbcfdd";
    for (const [bx, by, r] of [[tx - 4, ty - 32, 16], [tx + 20, ty - 40, 15]]) {
      ctx.beginPath();
      ctx.arc(bx, by, r, 0, Math.PI * 2);
      ctx.fill();
    }
  } else {
    ctx.fillStyle = "#ffe08a";
    ctx.beginPath();
    ctx.arc(272, Math.max(24, hy - 110), 18, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.9)";
    for (const [cx, cy, sp] of [[62, hy - 108, 14], [186, hy - 128, 11]]) {
      const y = Math.max(18, cy);
      ctx.beginPath();
      ctx.arc(cx, y, sp, 0, Math.PI * 2);
      ctx.arc(cx + sp, y + 4, sp * 0.8, 0, Math.PI * 2);
      ctx.arc(cx - sp, y + 5, sp * 0.7, 0, Math.PI * 2);
      ctx.fill();
    }
    // rolling hills sitting on the horizon
    ctx.fillStyle = "#7fc47a";
    for (const [cx, r] of [[40, 46], [130, 38], [240, 52], [310, 34]]) {
      ctx.beginPath();
      ctx.arc(cx, hy + 6, r, Math.PI, 0);
      ctx.fill();
    }
  }
}

/**
 * The floor belt: a trapezoid receding to the vanishing point. Depth rows are
 * spaced on a squared curve so they bunch up toward the horizon, and the
 * converging seams point at the VP — the two cues that make a flat fill read as
 * a ground plane.
 */
function drawFloor(ctx, bg, horizonY, viewH) {
  const th = FLOOR[themeOf(bg)];
  const depth = viewH - horizonY;

  const grad = ctx.createLinearGradient(0, horizonY, 0, viewH);
  grad.addColorStop(0, th.far);
  grad.addColorStop(1, th.base);
  ctx.fillStyle = grad;
  ctx.fillRect(0, horizonY, VIEW_W, depth);

  // depth rows
  ctx.fillStyle = th.line;
  for (let i = 1; i < 9; i++) {
    const y = horizonY + depth * Math.pow(i / 9, 1.9);
    const hgt = Math.max(1, depth * 0.012 * (i / 9) * 3);
    if (i % 2 === 0) ctx.fillRect(0, y, VIEW_W, hgt);
  }

  // seams converging on the vanishing point
  ctx.strokeStyle = th.line;
  ctx.lineWidth = 1;
  for (let i = -4; i <= 4; i++) {
    if (i === 0) continue;
    ctx.beginPath();
    ctx.moveTo(VP_X + i * 6, horizonY);
    ctx.lineTo(VP_X + i * 92, viewH);
    ctx.stroke();
  }

  // horizon seam + aerial haze fading into the backdrop
  ctx.fillStyle = "rgba(59,54,72,0.18)";
  ctx.fillRect(0, horizonY, VIEW_W, 1);
  const haze = ctx.createLinearGradient(0, horizonY, 0, horizonY + depth * 0.45);
  haze.addColorStop(0, th.fog);
  haze.addColorStop(1, "rgba(255,255,255,0)");
  ctx.globalAlpha = 0.5;
  ctx.fillStyle = haze;
  ctx.fillRect(0, horizonY, VIEW_W, depth * 0.45);
  ctx.globalAlpha = 1;
}

/** A belt prop, drawn at its depth scale with a contact shadow. */
function drawProp(ctx, prop, x, y, depthK) {
  const k = depthK * PROP_SCALE;
  ctx.fillStyle = "rgba(59,54,72,0.14)";
  ctx.beginPath();
  ctx.ellipse(x, y, 6 * k, 2 * k, 0, 0, Math.PI * 2);
  ctx.fill();

  const s = (w, h, c, dx = 0, dy = 0) => {
    ctx.fillStyle = c;
    ctx.fillRect(x + dx * k, y + dy * k, w * k, h * k);
  };

  if (prop.type === "flower") {
    s(1.6, 8, "#5cb85c", -0.8, -8);
    s(4, 4, prop.c, -2, -12);
    s(1.6, 1.6, "#f7d154", -0.8, -10.8);
  } else if (prop.type === "grass") {
    for (const dx of [-4, -1, 2, 5]) {
      s(1.6, 7 + (dx % 3) * 1.6, "#5fae5c", dx, -7 - (dx % 3) * 1.6);
    }
  } else if (prop.type === "petal-pile") {
    for (const [dx, dy] of [[-5, -3], [-1, -4], [3, -3], [0, -1.6], [-3, -1.6]]) {
      s(3.2, 2.4, "#f7b8cd", dx, dy);
    }
  } else if (prop.type === "shell") {
    s(6.4, 4.8, "#fdf0e0", -3.2, -4.8);
    s(6.4, 1.6, "#e8d2b8", -3.2, -1.6);
    s(1.6, 3.2, "#e8d2b8", -0.8, -4);
  } else if (prop.type === "starfish") {
    s(2.4, 7, "#f28a7a", -1.2, -7);
    s(7, 2.4, "#f28a7a", -3.5, -4.8);
    s(2.4, 2.4, "#f7a8a0", -1.2, -4.8);
  } else if (prop.type === "rock") {
    s(9.6, 4.8, "#5b5794", -4.8, -4.8);
    s(6.4, 2.4, "#6d68a8", -3.2, -6.4);
  } else if (prop.type === "crystal") {
    s(3.2, 11, "#8fd9e8", -1.6, -11);
    s(1.6, 8, "#c2f0f7", -1.6, -8);
    s(2.4, 6.4, "#7ac4d6", 1.6, -6.4);
  }
}

/**
 * Mount the pet scene onto a canvas. Returns a controller:
 *   { hop(), hearts(), sparkle(), celebrate(), destroy(), onTap(fn), headPx() }
 *
 * opts.bottomInset (CSS px) pulls the near edge of the belt up by that much, so
 * a full-bleed stage can run under the nav bar without the pet walking behind it.
 * opts.wander (default true) — false parks the pet centre-stage, which is what
 * the collection preview wants.
 */
export function mountPetView(canvas, opts = {}) {
  const ctx = canvas.getContext("2d");
  const wanders = opts.wander !== false;

  let viewH = 230;
  let horizonY = 120;
  let beltFar = 130;
  let beltNear = 196;
  let cssW = 0;
  let cssH = 0;

  /** Match the backing store to the element's box; recomputes the belt geometry. */
  function syncSize() {
    const w = canvas.clientWidth || VIEW_W;
    const h = canvas.clientHeight || 230;
    if (w === cssW && h === cssH) return;
    cssW = w;
    cssH = h;
    viewH = Math.max(160, Math.round((VIEW_W * h) / w));
    const inset = Math.round((opts.bottomInset || 0) * (VIEW_W / w));
    // The belt is the bottom ~46% of the scene, clamped so a short preview still
    // gets some depth and a tall portrait stage doesn't push the horizon into
    // the HUD.
    const beltH = Math.min(Math.max(viewH * 0.46, 84), 340);
    beltNear = viewH - inset - 10;
    horizonY = Math.max(40, beltNear - beltH);
    beltFar = horizonY + beltH * 0.14; // keep the pet off the horizon seam
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    canvas.width = Math.round(VIEW_W * dpr);
    canvas.height = Math.round(viewH * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = false;
    clampPet();
  }

  // ---- belt space ----

  /** Depth of a screen row, 0 (far) .. 1 (near). */
  const depthOf = (y) => Math.max(0, Math.min(1, (y - beltFar) / (beltNear - beltFar)));
  /** Screen row for a depth. */
  const rowOf = (d) => beltFar + (beltNear - beltFar) * d;
  /** Screen x for a belt coordinate u (-0.5..0.5) at depth d. */
  const colOf = (u, d) => VP_X + u * VIEW_W * spreadAt(d);

  // ---- pet state ----

  let alive = true;
  let hopStart = 0;
  let blinkAt = performance.now() + 1800 + Math.random() * 2200;
  let blinking = false;
  let last = performance.now();
  const particles = []; // {x,y,vx,vy,life,age,type,color}

  const pet = {
    u: 0,
    d: 0.62,
    tu: 0,
    td: 0.62,
    state: "idle",
    until: 0,
    phase: 0,
    flip: false, // the only facing state there is: mirrored or not
  };

  function currentView() {
    const stage = stageForLevel(getState().pet.level);
    return { stage, meta: STAGES[stage] };
  }

  /** Pet's footprint on screen: centre x, floor y, and the depth scale there. */
  function petScreen() {
    const k = scaleAt(pet.d);
    return { x: colOf(pet.u, pet.d), y: rowOf(pet.d), k };
  }

  /** Half the pet's on-screen width, in belt-u units at its current depth. */
  function halfSpanU() {
    const { stage, meta } = currentView();
    const halfPx = (stageSize(stage).w / 2) * meta.scale * scaleAt(pet.d);
    return halfPx / (VIEW_W * spreadAt(pet.d));
  }

  function clampPet() {
    const lim = Math.max(0.02, 0.5 - halfSpanU());
    pet.u = Math.max(-lim, Math.min(lim, pet.u));
    pet.tu = Math.max(-lim, Math.min(lim, pet.tu));
    pet.d = Math.max(0, Math.min(1, pet.d));
    pet.td = Math.max(0, Math.min(1, pet.td));
  }

  /** How far (u, d) is from the pet right now, in on-screen scene units. */
  function screenDelta(u, d) {
    return {
      dx: (u - pet.u) * VIEW_W * spreadAt(pet.d),
      dy: (d - pet.d) * (beltNear - beltFar),
    };
  }

  /**
   * Pick somewhere to amble to. Every trip has to carry real sideways travel:
   * the pet only has a camera-facing sprite, so a straight walk up the belt
   * would read as moon-walking. Forcing a lateral component turns every leg
   * into an angled stroll, which reads correctly with the sprite we have.
   */
  const MIN_LATERAL = 0.45; // |dx| as a fraction of the trip's length

  function pickTarget() {
    const lim = Math.max(0.02, 0.5 - halfSpanU());
    let best = null;
    for (let i = 0; i < 12; i++) {
      const u = (Math.random() * 2 - 1) * lim;
      const d = 0.06 + Math.random() * 0.9;
      const { dx, dy } = screenDelta(u, d);
      const dist = Math.hypot(dx, dy);
      // Reject dawdling little shuffles; a wander should actually go somewhere.
      if (dist < 55) continue;
      const lateral = Math.abs(dx) / dist;
      if (lateral >= MIN_LATERAL) {
        pet.tu = u;
        pet.td = d;
        return;
      }
      if (!best || lateral > best.lateral) best = { u, d, lateral };
    }
    if (best) {
      pet.tu = best.u;
      pet.td = best.d;
      return;
    }
    // Nothing sampled cleared the bar — the pet is boxed in against an edge.
    // Cross the belt instead, which is lateral by construction.
    pet.tu = -Math.sign(pet.u || 1) * lim * (0.5 + Math.random() * 0.5);
    pet.td = 0.06 + Math.random() * 0.9;
  }

  function updatePet(t, dt) {
    // An egg has nothing to walk on, so it stays put and wobbles (see drawPet).
    const parked = !wanders || stageForLevel(getState().pet.level) === "egg";
    if (parked) {
      pet.u = 0;
      pet.d = 0.62;
      pet.state = "idle";
      pet.flip = false;
      return;
    }

    if (pet.state === "idle") {
      // A glance the other way partway through a pause keeps the idle alive now
      // that facing is the only thing the pet can change while standing still.
      if (pet.glanceAt && t >= pet.glanceAt) {
        pet.flip = !pet.flip;
        pet.glanceAt = 0;
      }
      if (t >= pet.until) {
        pickTarget();
        pet.state = "walk";
      }
      return;
    }

    // Everything below is in scene units, not belt units: a step of u covers far
    // less ground than a step of d, so mixing them raw makes the pet creep
    // sideways and race through depth.
    const { dx, dy } = screenDelta(pet.tu, pet.td);
    const dist = Math.hypot(dx, dy);
    if (dist < 1.5) {
      const pause = 900 + Math.random() * 3200;
      pet.state = "idle";
      pet.until = t + pause;
      pet.phase = 0;
      pet.glanceAt = Math.random() < 0.45 ? t + 400 + Math.random() * pause * 0.55 : 0;
      return;
    }

    // Distant steps cover less ground, same as they'd look from the camera.
    const speed = WALK_SPEED * scaleAt(pet.d); // scene units/sec
    const move = Math.min(1, (speed * dt) / dist);
    pet.u += (pet.tu - pet.u) * move;
    pet.d += (pet.td - pet.d) * move;
    pet.phase += dt * 7.5;

    // Facing is a single bit now. The threshold keeps the pet from flapping
    // around as dx passes through zero on the last step of a trip.
    if (Math.abs(dx) > 2) pet.flip = dx < 0;
    clampPet();
  }

  function spawn(type, count) {
    const { stage, meta } = currentView();
    const { x, y, k } = petScreen();
    const size = stageSize(stage);
    const w = size.w * meta.scale * k;
    const h = size.h * meta.scale * k;
    const topY = y - h;
    for (let i = 0; i < count; i++) {
      if (type === "heart") {
        particles.push({
          type, x: x + (Math.random() - 0.5) * w, y: topY + Math.random() * 14,
          vx: (Math.random() - 0.5) * 12, vy: -26 - Math.random() * 18,
          life: 1300, age: 0,
        });
      } else if (type === "sparkle") {
        particles.push({
          type, x: x + (Math.random() - 0.5) * (w + 30), y: topY + Math.random() * h,
          vx: (Math.random() - 0.5) * 20, vy: -14 - Math.random() * 24,
          life: 1000, age: 0,
        });
      } else if (type === "confetti") {
        particles.push({
          type, x: Math.random() * VIEW_W, y: -8,
          vx: (Math.random() - 0.5) * 22, vy: 34 + Math.random() * 30,
          life: 3200, age: 0,
          color: ["#f7a8b8", "#8fd9a8", "#f7d154", "#5d9be8", "#e85d5d"][i % 5],
        });
      }
    }
  }

  function drawPet(t) {
    const s = getState();
    const { stage, meta } = currentView();
    const { x, y, k } = petScreen();

    let hopY = 0;
    if (hopStart) {
      const ht = (t - hopStart) / 420;
      if (ht >= 1) hopStart = 0;
      else hopY = -Math.sin(ht * Math.PI) * 26 * k;
    }
    const bob = pet.state === "idle" ? Math.sin(t / 420) * 2.2 * k : 0;

    // contact shadow stays on the floor while the pet leaves it
    const size = stageSize(stage);
    const shadowR = size.w * meta.scale * k * 0.42 + hopY * 0.35;
    ctx.fillStyle = "rgba(59,54,72,0.18)";
    ctx.beginPath();
    ctx.ellipse(x, y, Math.max(3, shadowR), Math.max(1.5, 5 * k), 0, 0, Math.PI * 2);
    ctx.fill();

    if (t > blinkAt) {
      blinking = true;
      if (t > blinkAt + 130) {
        blinking = false;
        blinkAt = t + 1600 + Math.random() * 2600;
      }
    }

    const buf = renderPetBuffer({
      stage,
      flip: pet.flip,
      mood: "happy",
      blink: blinking,
      walk: pet.state === "walk" ? { phase: pet.phase } : null,
      equipped: s.pet.equipped,
      items: ITEMS,
    });
    const f = (meta.scale * k) / BUF; // scene units per buffer pixel
    ctx.drawImage(
      buf.canvas,
      x - buf.footX * f,
      y - buf.footY * f + hopY + bob,
      buf.canvas.width * f,
      buf.canvas.height * f,
    );
  }

  function frame(t) {
    if (!alive) return;
    syncSize();
    const dt = Math.min(0.05, (t - last) / 1000); // a backgrounded tab must not teleport the pet
    last = t;
    const s = getState();
    const bg = themeOf(s.economy.background);

    ctx.clearRect(0, 0, VIEW_W, viewH);
    drawBackdrop(ctx, bg, t, horizonY);
    drawFloor(ctx, bg, horizonY, viewH);

    updatePet(t, dt);

    // ambient particles per background
    if (bg === "bg-sakura" && Math.random() < 0.06) {
      particles.push({
        type: "petal", x: Math.random() * VIEW_W, y: -6,
        vx: 8 + Math.random() * 10, vy: 16 + Math.random() * 10,
        life: 9000, age: 0,
      });
    }

    // Everything standing on the belt, drawn far to near.
    const belt = PROPS[bg].map((p) => ({ kind: "prop", d: p.d, p }));
    belt.push({ kind: "pet", d: pet.d });
    belt.sort((a, b) => a.d - b.d);
    for (const item of belt) {
      if (item.kind === "pet") {
        drawPet(t);
      } else {
        const d = item.p.d;
        drawProp(ctx, item.p, colOf(item.p.u, d), rowOf(d), scaleAt(d));
      }
    }

    // particles
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.age += 16.7;
      if (p.age > p.life) {
        particles.splice(i, 1);
        continue;
      }
      const pdt = 16.7 / 1000;
      p.x += p.vx * pdt;
      p.y += p.vy * pdt;
      const fade = 1 - p.age / p.life;
      if (p.type === "heart") {
        p.vy += 6 * pdt;
        ctx.globalAlpha = fade;
        ctx.fillStyle = "#e85d78";
        const sc = 1 + (1 - fade) * 0.4;
        ctx.font = `${Math.round(9 * sc)}px sans-serif`;
        ctx.fillText("♥", p.x, p.y);
      } else if (p.type === "sparkle") {
        ctx.globalAlpha = fade;
        ctx.fillStyle = "#ffe680";
        ctx.fillRect(p.x, p.y, 3, 3);
        ctx.fillRect(p.x - 3, p.y, 2, 2);
      } else if (p.type === "confetti") {
        p.vy += 14 * pdt;
        ctx.globalAlpha = Math.min(1, fade * 2);
        ctx.fillStyle = p.color;
        ctx.fillRect(p.x, p.y + Math.sin(p.age / 120 + p.x) * 2, 5, 3);
      } else if (p.type === "petal") {
        ctx.globalAlpha = Math.min(1, fade * 3);
        ctx.fillStyle = "#f7b8cd";
        ctx.fillRect(p.x + Math.sin(p.age / 400) * 8, p.y, 4, 3);
      }
      ctx.globalAlpha = 1;
    }

    requestAnimationFrame(frame);
  }

  syncSize();
  requestAnimationFrame(frame);

  return {
    hop() {
      hopStart = performance.now();
    },
    hearts() {
      spawn("heart", 7);
    },
    sparkle() {
      spawn("sparkle", 12);
    },
    celebrate() {
      spawn("confetti", 40);
    },
    destroy() {
      alive = false;
    },
    /** Centre of the pet's head, in CSS px from the canvas top-left. */
    headPx() {
      const scale = cssH / viewH || 1;
      const { stage, meta } = currentView();
      const { x, y, k } = petScreen();
      return { x: x * (cssW / VIEW_W || 1), y: (y - stageSize(stage).h * meta.scale * k) * scale };
    },
    onTap(handler) {
      canvas.addEventListener("pointerdown", (e) => {
        const rect = canvas.getBoundingClientRect();
        const x = ((e.clientX - rect.left) / rect.width) * VIEW_W;
        const y = ((e.clientY - rect.top) / rect.height) * viewH;
        const { stage, meta } = currentView();
        const p = petScreen();
        const size = stageSize(stage);
        const w = size.w * meta.scale * p.k;
        const h = size.h * meta.scale * p.k;
        if (
          x >= p.x - w / 2 - 12 && x <= p.x + w / 2 + 12 &&
          y >= p.y - h - 16 && y <= p.y + 8
        ) {
          handler();
        }
      });
    },
  };
}
