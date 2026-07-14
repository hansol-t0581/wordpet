// Boot (architecture.md §4): load save → idle-coin accrual → reconcile → mount
// UI. Also: router, bottom nav, first-run naming, welcome-back toast, SW,
// UI language (KO/EN).

import { load, persist } from "../core/save.js";
import { initStore, getState, update } from "../core/store.js";
import { now } from "../core/clock.js";
import { kstDate } from "../core/kst.js";
import { on } from "../core/events.js";
import { t, setLang } from "../core/i18n.js";
import { accrueIdleCoins } from "../game/economy.js";
import { reconcile } from "../game/rewards.js";
import { renderHome } from "./screens/home.js";
import { renderReview } from "./screens/review.js";
import { renderCollection } from "./screens/collection.js";
import { renderGacha } from "./screens/gacha.js";
import { renderSettings } from "./screens/settings.js";
import { unlockAudio, sfx } from "./audio.js";
import { toast } from "./fx.js";

const SCREENS = {
  home: renderHome,
  review: renderReview,
  collection: renderCollection,
  gacha: renderGacha,
  settings: renderSettings,
};

const NAV = [
  { id: "home", icon: "🏠" },
  { id: "collection", icon: "👒" },
  { id: "gacha", icon: "🎰" },
  { id: "settings", icon: "⚙️" },
];

let cleanup = null;
let current = null;

const ctx = {
  go(name) {
    if (cleanup) cleanup();
    current = name;
    const root = document.getElementById("screen");
    root.scrollTop = 0;
    window.scrollTo(0, 0);
    cleanup = SCREENS[name](root, ctx) || null;
    for (const btn of document.querySelectorAll(".nav-btn")) {
      btn.classList.toggle("active", btn.dataset.screen === name);
    }
  },
};

function renderNav() {
  const nav = document.getElementById("nav");
  nav.innerHTML = NAV.map(
    (n) => `<button class="nav-btn ${n.id === current ? "active" : ""}" data-screen="${n.id}"><span class="nav-icon">${n.icon}</span><span class="nav-label">${t(`nav.${n.id}`)}</span></button>`,
  ).join("");
}

function applyLang() {
  setLang(getState().player.settings.lang);
  document.documentElement.lang = getState().player.settings.lang;
  document.title = t("app.title");
}

/** Apply elapsed time (idle coins, date rollover). Returns coins banked. */
function applyTime() {
  let coins = 0;
  update((s) => {
    coins = accrueIdleCoins(s, now());
    reconcile(s, kstDate(now()));
    s.player.lastSeenAt = now();
  });
  return coins;
}

function firstRunModal() {
  const modal = document.createElement("div");
  modal.className = "modal-backdrop first-run";
  modal.innerHTML = `
    <div class="modal card">
      <div class="first-run-emoji">🥚</div>
      <h2>${t("firstrun.title")}</h2>
      <p>${t("firstrun.body")}</p>
      <input type="text" id="fr-name" maxlength="8" value="콩이" />
      <button class="btn btn-primary btn-big" id="fr-ok">${t("firstrun.start")}</button>
    </div>`;
  document.getElementById("fx-layer").appendChild(modal);
  modal.querySelector("#fr-ok").addEventListener("click", () => {
    unlockAudio();
    const name = modal.querySelector("#fr-name").value.trim() || "콩이";
    update((s) => {
      s.pet.name = name;
      s.player.named = true;
    });
    sfx.unlock();
    modal.remove();
    toast(t("firstrun.toast", { name }), { icon: "🥚", duration: 3400 });
  });
}

function boot() {
  const save = load(now());
  initStore(save);
  persist(save);
  applyLang();

  const coins = applyTime();

  const nav = document.getElementById("nav");
  renderNav();
  nav.addEventListener("click", (e) => {
    const btn = e.target.closest(".nav-btn");
    if (!btn || btn.dataset.screen === current) return;
    sfx.tap();
    ctx.go(btn.dataset.screen);
  });

  // language switch (from settings): re-label nav + re-render the screen
  on("lang:changed", () => {
    applyLang();
    renderNav();
    ctx.go(current);
  });

  ctx.go("home");

  // one-time audio unlock on the first gesture anywhere
  document.addEventListener("pointerdown", unlockAudio, { once: true });

  if (!getState().player.named) {
    firstRunModal();
  } else if (coins >= 4) {
    toast(t("welcome.back", { coins }), { icon: "🌱", duration: 3200 });
  }

  // periodic tick while the app is open (idle coins, date rollover)
  setInterval(() => {
    applyTime();
  }, 30000);

  // catch up whenever the app returns to the foreground; save on hide
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      const coins = applyTime();
      if (coins >= 4) toast(t("welcome.back", { coins }), { icon: "🌱" });
    } else {
      update((s) => {
        s.player.lastSeenAt = now();
      });
    }
  });

  // installable PWA (works offline once visited)
  if ("serviceWorker" in navigator && location.protocol === "https:") {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
}

boot();
