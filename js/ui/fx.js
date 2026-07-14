// DOM-level effects: toasts, floating reward text, full-screen celebration
// overlays. All appended to #fx-layer so screens never manage them.

import { ITEMS } from "../game/items.js";
import { t } from "../core/i18n.js";

function layer() {
  return document.getElementById("fx-layer");
}

export function toast(msg, { icon = "", duration = 2600 } = {}) {
  const el = document.createElement("div");
  el.className = "toast";
  el.innerHTML = `${icon ? `<span class="toast-icon">${icon}</span>` : ""}<span>${msg}</span>`;
  layer().appendChild(el);
  requestAnimationFrame(() => el.classList.add("show"));
  setTimeout(() => {
    el.classList.remove("show");
    setTimeout(() => el.remove(), 400);
  }, duration);
}

/** Small floating "+10" style text rising from an element. */
export function floatText(fromEl, text, cls = "") {
  const rect = fromEl.getBoundingClientRect();
  const el = document.createElement("div");
  el.className = `float-text ${cls}`;
  el.textContent = text;
  el.style.left = `${rect.left + rect.width / 2}px`;
  el.style.top = `${rect.top}px`;
  layer().appendChild(el);
  requestAnimationFrame(() => el.classList.add("rise"));
  setTimeout(() => el.remove(), 1400);
}

/** Full-screen banner for milestone unlocks. */
export function unlockBanner(itemId) {
  const item = ITEMS[itemId];
  if (!item) return;
  const el = document.createElement("div");
  el.className = "unlock-banner";
  el.innerHTML = `
    <div class="unlock-card">
      <div class="unlock-title">${t("fx.newItem")}</div>
      <div class="unlock-name">${t(`item.${itemId}`)}</div>
      <div class="unlock-hint">${t("fx.equipHint")}</div>
    </div>`;
  layer().appendChild(el);
  requestAnimationFrame(() => el.classList.add("show"));
  setTimeout(() => {
    el.classList.remove("show");
    setTimeout(() => el.remove(), 500);
  }, 2400);
}

/** Full-screen evolution celebration with the new stage's sprite. */
export function evolutionOverlay(stage, onClosed) {
  const el = document.createElement("div");
  el.className = "evolve-overlay";
  const isHatch = stage === "baby";
  el.innerHTML = `
    <div class="evolve-inner card">
      <div class="evolve-text">${isHatch ? t("fx.hatched") : t("fx.evolved")}</div>
      <canvas class="evolve-canvas" width="120" height="120"></canvas>
      <div class="evolve-stage">${t("fx.stageOf", { stage: t(`stage.${stage}`) })}</div>
      <button class="btn btn-primary evolve-close">${t("fx.nice")}</button>
    </div>`;
  layer().appendChild(el);

  drawStageSprite(el.querySelector(".evolve-canvas"), stage);
  requestAnimationFrame(() => el.classList.add("show"));
  el.querySelector(".evolve-close").addEventListener("click", () => {
    el.classList.remove("show");
    setTimeout(() => {
      el.remove();
      if (onClosed) onClosed();
    }, 350);
  });
}

async function drawStageSprite(canvas, stage) {
  const { STAGES, drawMap, drawFace } = await import("./sprites.js");
  const meta = STAGES[stage];
  if (!meta) return;
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  const cols = meta.map[0].length;
  const rows = meta.map.length;
  const scale = Math.floor(Math.min(canvas.width / cols, canvas.height / rows));
  const x = Math.floor((canvas.width - cols * scale) / 2);
  const y = Math.floor((canvas.height - rows * scale) / 2);
  // temporarily use the stage's own scale for face helper by drawing manually
  const saved = meta.scale;
  meta.scale = scale;
  drawMap(ctx, meta.map, x, y, scale);
  drawFace(ctx, stage, x, y, "happy", false);
  meta.scale = saved;
}
