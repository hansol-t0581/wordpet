// Collection: equip accessories, browse the milestone table (visible from day
// one — transparent rules), gacha items, and backgrounds.

import { getState, update } from "../../core/store.js";
import { on } from "../../core/events.js";
import { t } from "../../core/i18n.js";
import { ITEMS } from "../../game/items.js";
import { MILESTONES } from "../../game/rewards.js";
import { mountPetView } from "../petview.js";
import { sfx } from "../audio.js";
import { toast } from "../fx.js";

const ITEM_EMOJI = {
  nametag: "🏷️", scarf: "🧣", hat: "🧢", glasses: "👓", crown: "👑",
  backpack: "🎒", goldmedal: "🥇", pencil: "✏️", ribbon: "🎀", bowtie: "🎀",
  flower: "🌸", clover: "🍀", strawhat: "👒", sunglasses: "🕶️", balloon: "🎈",
  cape: "🦸", "bg-beach": "🏖️", "bg-sakura": "🌸", "bg-space": "🌌",
};

export function renderCollection(root) {
  root.innerHTML = `
    <div class="screen collection-screen">
      <header class="screen-header"><h1>${t("collection.title")}</h1></header>
      <div class="pet-preview-wrap">
        <canvas id="preview-canvas" class="pet-canvas pet-canvas-small"></canvas>
      </div>
      <section class="card">
        <h2 class="section-title">${t("collection.milestones")} <small>${t("collection.milestonesSub")}</small></h2>
        <div class="item-grid" id="milestone-grid"></div>
      </section>
      <section class="card">
        <h2 class="section-title">${t("collection.gachaItems")} <small>${t("collection.gachaItemsSub")}</small></h2>
        <div class="item-grid" id="gacha-grid"></div>
      </section>
      <section class="card">
        <h2 class="section-title">${t("collection.backgrounds")} <small>${t("collection.backgroundsSub")}</small></h2>
        <div class="item-grid" id="bg-grid"></div>
      </section>
    </div>
  `;

  // The preview is for judging outfits, so the pet holds still and faces us
  // instead of wandering off mid-decision.
  const petView = mountPetView(root.querySelector("#preview-canvas"), { wander: false });

  function ownedIds() {
    const s = getState();
    return new Set([...s.rewards.unlocked, ...s.economy.owned]);
  }

  function toggleEquip(id) {
    const item = ITEMS[id];
    update((s) => {
      if (s.pet.equipped.includes(id)) {
        s.pet.equipped = s.pet.equipped.filter((e) => e !== id);
      } else {
        // one item per slot: remove same-slot item first
        s.pet.equipped = s.pet.equipped.filter((e) => ITEMS[e] && ITEMS[e].slot !== item.slot);
        s.pet.equipped.push(id);
      }
    });
    sfx.tap();
  }

  function refresh() {
    const s = getState();
    const owned = ownedIds();

    // milestones — always the full table, locked ones show their condition
    const msGrid = root.querySelector("#milestone-grid");
    msGrid.innerHTML = "";
    for (const m of MILESTONES) {
      const has = owned.has(m.id);
      const cell = document.createElement("button");
      cell.className = `item-cell ${has ? "" : "locked"} ${s.pet.equipped.includes(m.id) ? "equipped" : ""}`;
      cell.innerHTML = `
        <span class="item-emoji">${has ? ITEM_EMOJI[m.id] : "🔒"}</span>
        <span class="item-name">${t(`item.${m.id}`)}</span>
        <span class="item-cond">${t(`ms.${m.id}`)}</span>`;
      if (has) cell.addEventListener("click", () => toggleEquip(m.id));
      msGrid.appendChild(cell);
    }

    // gacha wearables
    const gGrid = root.querySelector("#gacha-grid");
    gGrid.innerHTML = "";
    for (const id of Object.keys(ITEMS)) {
      const item = ITEMS[id];
      if (item.source !== "gacha" || item.slot === "background") continue;
      const has = owned.has(id);
      const cell = document.createElement("button");
      cell.className = `item-cell ${has ? "" : "locked"} ${s.pet.equipped.includes(id) ? "equipped" : ""} rarity-${item.rarity}`;
      cell.innerHTML = `
        <span class="item-emoji">${has ? ITEM_EMOJI[id] : "❓"}</span>
        <span class="item-name">${has ? t(`item.${id}`) : "???"}</span>
        <span class="item-cond">${t(`rarity.${item.rarity}`)}</span>`;
      if (has) cell.addEventListener("click", () => toggleEquip(id));
      gGrid.appendChild(cell);
    }

    // backgrounds (default + owned)
    const bgGrid = root.querySelector("#bg-grid");
    bgGrid.innerHTML = "";
    const bgs = [{ id: null, name: t("collection.defaultBg"), emoji: "🌿" }].concat(
      Object.keys(ITEMS)
        .filter((id) => ITEMS[id].slot === "background")
        .map((id) => ({ id, name: t(`item.${id}`), emoji: ITEM_EMOJI[id], rarity: ITEMS[id].rarity })),
    );
    for (const bg of bgs) {
      const has = bg.id === null || owned.has(bg.id);
      const active = s.economy.background === bg.id;
      const cell = document.createElement("button");
      cell.className = `item-cell ${has ? "" : "locked"} ${active ? "equipped" : ""} ${bg.rarity ? `rarity-${bg.rarity}` : ""}`;
      cell.innerHTML = `
        <span class="item-emoji">${has ? bg.emoji : "❓"}</span>
        <span class="item-name">${has ? bg.name : "???"}</span>
        <span class="item-cond">${bg.rarity ? t(`rarity.${bg.rarity}`) : t("collection.defaultTag")}</span>`;
      if (has) {
        cell.addEventListener("click", () => {
          update((st) => {
            st.economy.background = bg.id;
          });
          sfx.tap();
          if (!active) toast(t("collection.bgChanged", { name: bg.name }), { icon: bg.emoji });
        });
      }
      bgGrid.appendChild(cell);
    }
  }

  const offState = on("state:changed", refresh);
  refresh();

  return () => {
    offState();
    petView.destroy();
  };
}
