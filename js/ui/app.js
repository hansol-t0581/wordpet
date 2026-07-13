// Boot (architecture.md §4): load save → offline tick → reconcile → mount UI.
// Also: router, bottom nav, first-run naming, welcome-back summary, SW.

import { load, persist } from "../core/save.js";
import { initStore, getState, update } from "../core/store.js";
import { now } from "../core/clock.js";
import { kstDate } from "../core/kst.js";
import { offlineTick } from "../game/pet.js";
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
  { id: "home", label: "홈", icon: "🏠" },
  { id: "collection", label: "컬렉션", icon: "👒" },
  { id: "gacha", label: "뽑기", icon: "🎰" },
  { id: "settings", label: "설정", icon: "⚙️" },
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

function mountNav() {
  const nav = document.getElementById("nav");
  nav.innerHTML = NAV.map(
    (n) => `<button class="nav-btn" data-screen="${n.id}"><span class="nav-icon">${n.icon}</span><span class="nav-label">${n.label}</span></button>`,
  ).join("");
  nav.addEventListener("click", (e) => {
    const btn = e.target.closest(".nav-btn");
    if (!btn || btn.dataset.screen === current) return;
    sfx.tap();
    ctx.go(btn.dataset.screen);
  });
}

/** Apply elapsed time (fullness, food, coins). Returns what was banked. */
function applyTime() {
  let food = 0;
  let coins = 0;
  update((s) => {
    food = offlineTick(s, now());
    coins = accrueIdleCoins(s, now());
    reconcile(s, kstDate(now()));
  });
  return { food, coins };
}

function firstRunModal() {
  const modal = document.createElement("div");
  modal.className = "modal-backdrop first-run";
  modal.innerHTML = `
    <div class="modal card">
      <div class="first-run-emoji">🥚</div>
      <h2>알을 발견했어요!</h2>
      <p>영어 단어를 공부하면 알이 부화하고<br>펫이 무럭무럭 자라요.<br>이름을 지어 줄까요?</p>
      <input type="text" id="fr-name" maxlength="8" value="콩이" />
      <button class="btn btn-primary btn-big" id="fr-ok">함께 시작하기!</button>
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
    toast(`${name}(이)와 함께 시작해요! 공부하면 알이 부화해요`, { icon: "🥚", duration: 3400 });
  });
}

function boot() {
  const save = load(now());
  initStore(save);
  persist(save);

  const gained = applyTime();

  mountNav();
  ctx.go("home");

  // one-time audio unlock on the first gesture anywhere
  document.addEventListener("pointerdown", unlockAudio, { once: true });

  if (!getState().player.named) {
    firstRunModal();
  } else if (gained.food > 0 || gained.coins >= 4) {
    const parts = [];
    if (gained.coins > 0) parts.push(`🪙 +${gained.coins}`);
    if (gained.food > 0) parts.push(`🍖 +${gained.food}`);
    toast(`다시 만나서 반가워요! ${parts.join(" · ")}`, { icon: "🌱", duration: 3200 });
  }

  // periodic tick while the app is open (decay, idle food/coins, date rollover)
  setInterval(() => {
    applyTime();
  }, 30000);

  // catch up whenever the app returns to the foreground; save on hide
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      const g = applyTime();
      if (g.food > 0 || g.coins >= 4) {
        toast(`다시 만나서 반가워요! ${[g.coins > 0 ? `🪙 +${g.coins}` : "", g.food > 0 ? `🍖 +${g.food}` : ""].filter(Boolean).join(" · ")}`, { icon: "🌱" });
      }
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
