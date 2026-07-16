// Canvas scene renderer: background, ambient particles, the pet (idle bob,
// blink, hop), equipped accessories. One rAF loop per mounted canvas.
//
// The scene is 320 logical units wide; its height follows the canvas element's
// aspect ratio, so the same code fills the full-bleed home stage and the small
// collection preview. Everything vertical is measured from `groundY`.

import { getState } from "../core/store.js";
import { stageForLevel } from "../game/pet.js";
import { STAGES, ACCESSORIES, drawMap, drawFace, stageSize } from "./sprites.js";
import { ITEMS } from "../game/items.js";

const VIEW_W = 320;

function mulberryish(i) {
  // cheap stable pseudo-random for star/flower placement
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

function drawBackground(ctx, bg, t, viewH, groundY) {
  // Sun/clouds/planet were placed for the short 320x230 scene, where they sit
  // right at the top. On the tall home stage that tucks them under the HUD, so
  // drop them clear of it.
  const ornY = groundY > 300 ? 66 : 0;
  const sky = ctx.createLinearGradient(0, 0, 0, groundY);
  if (bg === "bg-space") {
    sky.addColorStop(0, "#191637");
    sky.addColorStop(1, "#33305e");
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
  ctx.fillRect(0, 0, VIEW_W, groundY);

  if (bg === "bg-space") {
    const starField = groundY - 30;
    for (let i = 0; i < 40; i++) {
      const x = mulberryish(i) * VIEW_W;
      const y = mulberryish(i + 100) * starField;
      const tw = 0.4 + 0.6 * Math.abs(Math.sin(t / 700 + i));
      ctx.fillStyle = `rgba(255,255,240,${tw})`;
      const size = i % 7 === 0 ? 3 : 2;
      ctx.fillRect(x, y, size, size);
    }
    // ringed planet
    ctx.fillStyle = "#f0a35e";
    ctx.beginPath();
    ctx.arc(262, 52 + ornY, 17, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#ffd9a0";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(262, 54 + ornY, 28, 8, -0.25, 0, Math.PI * 2);
    ctx.stroke();
  } else if (bg === "bg-beach") {
    // sun
    ctx.fillStyle = "#ffe08a";
    ctx.beginPath();
    ctx.arc(266, 46 + ornY, 20, 0, Math.PI * 2);
    ctx.fill();
    // sea meets the sand at the ground line
    const seaTop = groundY - 56;
    ctx.fillStyle = "#5db8dd";
    ctx.fillRect(0, seaTop, VIEW_W, groundY - seaTop);
    ctx.fillStyle = "rgba(255,255,255,0.65)";
    for (let i = 0; i < 5; i++) {
      const wx = ((t / 40 + i * 90) % (VIEW_W + 60)) - 30;
      ctx.fillRect(wx, seaTop + 10 + i * 9, 26, 3);
    }
  } else if (bg === "bg-sakura") {
    // tree rooted on the ground line (ty = trunk top, trunk is 80 tall)
    const ty = groundY - 80;
    ctx.fillStyle = "#8a6d4f";
    ctx.fillRect(24, ty, 12, 80);
    ctx.fillRect(30, ty - 16, 10, 30);
    ctx.fillStyle = "#f7b8cd";
    for (const [bx, by, r] of [[30, ty - 20, 26], [58, ty - 28, 22], [12, ty - 30, 20], [42, ty - 46, 24]]) {
      ctx.beginPath();
      ctx.arc(bx, by, r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = "#fbcfdd";
    for (const [bx, by, r] of [[26, ty - 32, 16], [50, ty - 40, 15]]) {
      ctx.beginPath();
      ctx.arc(bx, by, r, 0, Math.PI * 2);
      ctx.fill();
    }
  } else {
    // default meadow: sun + clouds
    ctx.fillStyle = "#ffe08a";
    ctx.beginPath();
    ctx.arc(272, 44 + ornY, 18, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.9)";
    for (const [cx, cy, sp] of [[60, 46 + ornY, 14], [180, 30 + ornY, 11]]) {
      const drift = (t / 240 + cx) % (VIEW_W + 90) - 45;
      ctx.beginPath();
      ctx.arc(drift, cy, sp, 0, Math.PI * 2);
      ctx.arc(drift + sp, cy + 4, sp * 0.8, 0, Math.PI * 2);
      ctx.arc(drift - sp, cy + 5, sp * 0.7, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // ground
  if (bg === "bg-space") {
    ctx.fillStyle = "#4a4680";
    ctx.fillRect(0, groundY, VIEW_W, viewH - groundY);
    ctx.fillStyle = "#5b5794";
    for (let i = 0; i < 8; i++) {
      ctx.fillRect(mulberryish(i + 300) * VIEW_W, groundY + 6 + mulberryish(i + 400) * 20, 8, 4);
    }
  } else if (bg === "bg-beach") {
    ctx.fillStyle = "#f2dcab";
    ctx.fillRect(0, groundY, VIEW_W, viewH - groundY);
    ctx.fillStyle = "#e6c98e";
    for (let i = 0; i < 7; i++) {
      ctx.fillRect(mulberryish(i + 500) * VIEW_W, groundY + 8 + mulberryish(i + 600) * 18, 10, 3);
    }
  } else {
    ctx.fillStyle = bg === "bg-sakura" ? "#cfe8b8" : "#a8dd9c";
    ctx.fillRect(0, groundY, VIEW_W, viewH - groundY);
    ctx.fillStyle = bg === "bg-sakura" ? "#f7b8cd" : "#f7d154";
    for (let i = 0; i < 6; i++) {
      const fx = mulberryish(i + 700) * VIEW_W;
      const fy = groundY + 8 + mulberryish(i + 800) * 18;
      ctx.fillRect(fx, fy, 4, 4);
      ctx.fillStyle = i % 2 ? "#fdfdf6" : ctx.fillStyle;
    }
  }
}

/**
 * Mount the pet scene onto a canvas. Returns a controller:
 *   { hop(), hearts(), sparkle(), celebrate(), destroy(), onTap(fn), headTopPx() }
 *
 * opts.bottomInset (CSS px) lifts the ground line by that much, so a full-bleed
 * stage can run under the nav bar without the pet standing behind it.
 */
export function mountPetView(canvas, opts = {}) {
  const ctx = canvas.getContext("2d");

  let viewH = 230;
  let groundY = 196;
  let cssW = 0;
  let cssH = 0;

  /** Match the backing store to the element's box; recomputes the ground line. */
  function syncSize() {
    const w = canvas.clientWidth || VIEW_W;
    const h = canvas.clientHeight || 230;
    if (w === cssW && h === cssH) return;
    cssW = w;
    cssH = h;
    viewH = Math.max(160, Math.round((VIEW_W * h) / w));
    // ground band: the classic 34 units on short scenes, ~9% on tall ones,
    // plus whatever chrome the caller says is covering the bottom
    const inset = Math.round((opts.bottomInset || 0) * (VIEW_W / w));
    groundY = viewH - Math.max(34, Math.round(viewH * 0.09)) - inset;
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    canvas.width = Math.round(VIEW_W * dpr);
    canvas.height = Math.round(viewH * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = false;
  }

  let alive = true;
  let hopStart = 0;
  let blinkAt = performance.now() + 1800 + Math.random() * 2200;
  let blinking = false;
  const particles = []; // {x,y,vx,vy,life,age,type,color}

  function currentSize() {
    return stageSize(stageForLevel(getState().pet.level));
  }

  function spawn(type, count) {
    const { w, h } = currentSize();
    const cx = VIEW_W / 2;
    const topY = groundY - h;
    for (let i = 0; i < count; i++) {
      if (type === "heart") {
        particles.push({
          type, x: cx + (Math.random() - 0.5) * w, y: topY + Math.random() * 14,
          vx: (Math.random() - 0.5) * 12, vy: -26 - Math.random() * 18,
          life: 1300, age: 0,
        });
      } else if (type === "sparkle") {
        particles.push({
          type, x: cx + (Math.random() - 0.5) * (w + 30), y: topY + Math.random() * (groundY - topY),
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

  function frame(t) {
    if (!alive) return;
    syncSize();
    const s = getState();
    const stage = stageForLevel(s.pet.level);
    const meta = STAGES[stage];

    ctx.clearRect(0, 0, VIEW_W, viewH);
    drawBackground(ctx, s.economy.background, t, viewH, groundY);

    // ambient particles per background
    if (s.economy.background === "bg-sakura" && Math.random() < 0.06) {
      particles.push({
        type: "petal", x: Math.random() * VIEW_W, y: -6,
        vx: 8 + Math.random() * 10, vy: 16 + Math.random() * 10,
        life: 9000, age: 0,
      });
    }

    // pet position: idle bob (sin), hop (parabola)
    const { w, h } = stageSize(stage);
    const cx = Math.round((VIEW_W - w) / 2);
    const bobY = Math.sin(t / 420) * 2.2;
    let hopY = 0;
    if (hopStart) {
      const ht = (t - hopStart) / 420;
      if (ht >= 1) hopStart = 0;
      else hopY = -Math.sin(ht * Math.PI) * 26;
    }
    const px = cx;
    const py = Math.round(groundY - h + bobY + hopY);

    // shadow
    ctx.fillStyle = "rgba(59,54,72,0.16)";
    ctx.beginPath();
    ctx.ellipse(VIEW_W / 2, groundY - 1, w * 0.42 - hopY * 0.35, 5, 0, 0, Math.PI * 2);
    ctx.fill();

    // blink timing
    if (t > blinkAt) {
      blinking = true;
      if (t > blinkAt + 130) {
        blinking = false;
        blinkAt = t + 1600 + Math.random() * 2600;
      }
    }

    drawMap(ctx, meta.map, px, py, meta.scale);
    drawFace(ctx, stage, px, py, "happy", blinking);

    // equipped accessories (behind-body items first)
    const equipped = (s.pet.equipped || []).filter((id) => ITEMS[id] && ITEMS[id].slot !== "background");
    const order = { body: 0, neck: 1, head: 2, face: 3, held: 4 };
    equipped.sort((a, b) => (order[ITEMS[a].slot] ?? 9) - (order[ITEMS[b].slot] ?? 9));
    for (const id of equipped) {
      const item = ITEMS[id];
      const acc = ACCESSORIES[id];
      if (!acc) continue;
      const anchor = meta.anchors[item.slot];
      if (!anchor) continue;
      const accW = acc.map[0].length;
      const ax = px + Math.round((anchor[0] - accW / 2 + 0.5 + acc.dx) * meta.scale);
      const ay = py + Math.round((anchor[1] + acc.dy) * meta.scale);
      drawMap(ctx, acc.map, ax, ay, meta.scale);
    }

    // particles
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.age += 16.7;
      if (p.age > p.life) {
        particles.splice(i, 1);
        continue;
      }
      const dt = 16.7 / 1000;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      const fade = 1 - p.age / p.life;
      if (p.type === "heart") {
        p.vy += 6 * dt;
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
        p.vy += 14 * dt;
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
    /** Top of the pet's head, in CSS px down from the canvas top. */
    headTopPx() {
      const scale = cssH / viewH || 1;
      return (groundY - currentSize().h) * scale;
    },
    onTap(handler) {
      canvas.addEventListener("pointerdown", (e) => {
        const rect = canvas.getBoundingClientRect();
        const x = ((e.clientX - rect.left) / rect.width) * VIEW_W;
        const y = ((e.clientY - rect.top) / rect.height) * viewH;
        const { w, h } = currentSize();
        const left = (VIEW_W - w) / 2;
        if (x >= left - 12 && x <= left + w + 12 && y >= groundY - h - 16 && y <= groundY + 6) {
          handler();
        }
      });
    },
  };
}
