// Gacha: coins → capsule → cosmetic item. Odds and the full pool are shown
// openly (do-no-harm pillar: randomness is cosmetic-only, never paid).

import { getState, update } from "../../core/store.js";
import { on } from "../../core/events.js";
import { rollGacha, GACHA_COST, DUPLICATE_REFUND } from "../../game/economy.js";
import { ITEMS, GACHA_POOL, GACHA_ODDS, RARITY_LABEL } from "../../game/items.js";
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
        <h1>🎰 캡슐 뽑기</h1>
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

      <button class="btn btn-primary btn-big" id="roll-btn">캡슐 뽑기 (${GACHA_COST} 🪙)</button>
      <p class="gacha-note">코인은 학습과 기다림으로만 모여요. 뽑기는 꾸미기 아이템만 나와요.</p>

      <section class="card odds-card">
        <h2 class="section-title">📋 확률과 아이템 (전부 공개!)</h2>
        <div id="odds-list"></div>
        <p class="gacha-note">이미 가진 아이템이 나오면 ${DUPLICATE_REFUND} 🪙로 돌려받아요.</p>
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
          return `<span class="odds-item ${owned ? "owned" : ""}">${ITEM_EMOJI[id]} ${ITEMS[id].name}${owned ? " ✓" : ""}</span>`;
        })
        .join("");
      row.innerHTML = `
        <div class="odds-head"><b>${RARITY_LABEL[rarity]}</b> <span>${Math.round(GACHA_ODDS[rarity] * 100)}%</span></div>
        <div class="odds-items">${items}</div>`;
      odds.appendChild(row);
    }
  }

  function resultModal(result) {
    const item = ITEMS[result.itemId];
    const modal = document.createElement("div");
    modal.className = "modal-backdrop";
    modal.innerHTML = `
      <div class="modal card gacha-result rarity-${result.rarity}">
        <div class="gacha-result-rarity">${RARITY_LABEL[result.rarity]}</div>
        <div class="gacha-result-emoji">${ITEM_EMOJI[result.itemId]}</div>
        <div class="gacha-result-name">${item.name}</div>
        ${result.duplicate
          ? `<div class="gacha-result-dup">이미 가지고 있어요! +${result.refund} 🪙 환급</div>`
          : `<div class="gacha-result-new">NEW! 컬렉션에서 사용할 수 있어요</div>`}
        <button class="btn btn-primary" id="g-ok">확인</button>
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
