// DOM-level effects: toasts, floating reward text, full-screen celebration
// overlays. All appended to #fx-layer so screens never manage them.

import { ITEMS } from "../game/items.js";
import { t } from "../core/i18n.js";

function layer() {
  return document.getElementById("fx-layer");
}

/**
 * Vars for the "Now a/an <stage>!" line. Both languages need a grammatical
 * agreement the stage word decides, so it's computed rather than baked into the
 * string: English picks a/an on the initial vowel (an Egg, a Baby, a Teen, an
 * Adult), Korean picks 이/가 on whether the word ends in a consonant
 * (알이, 아기가, 청소년이, 어른이). A template can't do either on its own.
 */
function stageVars(stage) {
  const word = t(`stage.${stage}`);
  const last = word.charCodeAt(word.length - 1);
  const hangul = last >= 0xac00 && last <= 0xd7a3;
  return {
    stage: word,
    article: /^[aeiou]/i.test(word) ? "an" : "a",
    particle: hangul && (last - 0xac00) % 28 !== 0 ? "이" : "가",
  };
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
      <div class="evolve-stage">${t("fx.stageOf", stageVars(stage))}</div>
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

/**
 * The new stage, posed exactly as the stage poses it. This goes through
 * renderPetBuffer rather than drawing the body map directly: the legs are
 * separate maps, so a bare drawMap would show the adult floating legless on the
 * one screen whose whole job is showing off the new body.
 */
async function drawStageSprite(canvas, stage) {
  const { STAGES, BUF, stageSize, renderPetBuffer } = await import("./sprites.js");
  const { ITEMS } = await import("../game/items.js");
  if (!STAGES[stage]) return;
  const ctx = canvas.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const buf = renderPetBuffer({
    stage, flip: false, mood: "happy", blink: false, walk: null,
    equipped: [], items: ITEMS,
  });
  // Crop the buffer's accessory padding back off, then fit the pet to the box.
  const size = stageSize(stage);
  const cw = size.w * BUF;
  const ch = size.h * BUF;
  const sx = buf.footX - cw / 2;
  const sy = buf.footY - ch;
  const k = Math.min(canvas.width / cw, canvas.height / ch);
  ctx.drawImage(
    buf.canvas, sx, sy, cw, ch,
    Math.round((canvas.width - cw * k) / 2), Math.round((canvas.height - ch * k) / 2),
    Math.round(cw * k), Math.round(ch * k),
  );
}
