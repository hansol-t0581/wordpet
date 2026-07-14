// Gacha: coins → capsule → cosmetic item. Odds and the full pool are shown
// openly (do-no-harm pillar: randomness is cosmetic-only, never paid).

import { getState, update } from "../../core/store.js";
import { on } from "../../core/events.js";
import { t } from "../../core/i18n.js";
import { rollGacha, GACHA_COST, DUPLICATE_REFUND } from "../../game/economy.js";
import { GACHA_POOL, GACHA_ODDS } from "../../game/items.js";
import { sfx } from "../audio.js";

const ITEM_EMOJI = {
  ribbon: "🎀", bowtie: "🎀", flower: "🌸", clover: "🍀", strawhat: "👒",
  sunglasses: "🕶️", balloon: "🎈", cape: "🦸", "bg-beach": "🏖️",
  "bg-sakura": "🌸", "bg-space": "🌌",
};

export function renderGacha(root) {
  root.innerHTML = `
    <div class="screen gacha-screen">
      <header class="screen-header">
        <h1>${t("gacha.title")}</h1>
        <span class="chip coin-chip" id="coin-chip"></span>
      </header>

      <div class="gacha-machine card" id="machine">
        <div class="machine-dome">
          <span class="capsule c1">🔴</span><span class="capsule c2">🟡</span>
          <span class="capsule c3">🔵</span><span class="capsule c4">🟢</span>
          <span class="capsule c5">🟣</span>
        </div>
        <div class="machine-body">
          <div class="machine-slot" id="machine-slot"></div>
        </div>
      </div>

      <button class="btn btn-primary btn-big" id="roll-btn">${t("gacha.roll", { n: GACHA_COST })}</button>
      <p class="gacha-note">${t("gacha.note")}</p>

      <section class="card odds-card">
        <h2 class="section-title">${t("gacha.oddsTitle")}</h2>
        <div id="odds-list"></div>
        <p class="gacha-note">${t("gacha.dupNote", { n: DUPLICATE_REFUND })}</p>
      </section>
    </div>
  `;

  const machine = root.querySelector("#machine");
  const rollBtn = root.querySelector("#roll-btn");
  let rolling = false;

  function refresh() {
    const s = getState();
    root.querySelector("#coin-chip").textContent = `🪙 ${s.economy.coins}`;
    rollBtn.disabled = rolling || s.economy.coins < GACHA_COST;

    const odds = root.querySelector("#odds-list");
    odds.innerHTML = "";
    for (const rarity of ["common", "rare", "epic"]) {
      const row = document.createElement("div");
      row.className = `odds-row rarity-${rarity}`;
      const items = GACHA_POOL[rarity]
        .map((id) => {
          const owned = s.economy.owned.includes(id);
          return `<span class="odds-item ${owned ? "owned" : ""}">${ITEM_EMOJI[id]} ${t(`item.${id}`)}${owned ? " ✓" : ""}</span>`;
        })
        .join("");
      row.innerHTML = `
        <div class="odds-head"><b>${t(`rarity.${rarity}`)}</b> <span>${Math.round(GACHA_ODDS[rarity] * 100)}%</span></div>
        <div class="odds-items">${items}</div>`;
      odds.appendChild(row);
    }
  }

  function resultModal(result) {
    const modal = document.createElement("div");
    modal.className = "modal-backdrop";
    modal.innerHTML = `
      <div class="modal card gacha-result rarity-${result.rarity}">
        <div class="gacha-result-rarity">${t(`rarity.${result.rarity}`)}</div>
        <div class="gacha-result-emoji">${ITEM_EMOJI[result.itemId]}</div>
        <div class="gacha-result-name">${t(`item.${result.itemId}`)}</div>
        ${result.duplicate
          ? `<div class="gacha-result-dup">${t("gacha.dupResult", { n: result.refund })}</div>`
          : `<div class="gacha-result-new">${t("gacha.newResult")}</div>`}
        <button class="btn btn-primary" id="g-ok">${t("gacha.ok")}</button>
      </div>`;
    root.appendChild(modal);
    modal.querySelector("#g-ok").addEventListener("click", () => {
      sfx.tap();
      modal.remove();
    });
  }

  rollBtn.addEventListener("click", () => {
    if (rolling) return;
    const s = getState();
    if (s.economy.coins < GACHA_COST) return;
    rolling = true;
    rollBtn.disabled = true;
    sfx.gachaRoll();
    machine.classList.add("shaking");

    setTimeout(() => {
      machine.classList.remove("shaking");
      let result = null;
      update((st) => {
        result = rollGacha(st);
      });
      rolling = false;
      if (!result) {
        refresh();
        return;
      }
      const slot = root.querySelector("#machine-slot");
      slot.textContent = "⚪";
      setTimeout(() => {
        slot.textContent = "";
      }, 1200);
      if (result.duplicate) sfx.coin();
      else sfx.unlock();
      resultModal(result);
      refresh();
    }, 900);
  });

  const offState = on("state:changed", refresh);
  refresh();

  return () => offState();
}
