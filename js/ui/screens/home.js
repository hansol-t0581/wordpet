// Home: the pet, its growth, and the door into today's session.

import { getState } from "../../core/store.js";
import { on } from "../../core/events.js";
import { now } from "../../core/clock.js";
import { kstDate } from "../../core/kst.js";
import { t } from "../../core/i18n.js";
import { mood, xpForLevel, LEVEL_CAP, stageForLevel } from "../../game/pet.js";
import { buildDeck } from "../../game/deck.js";
import { ALL_CARDS } from "../../game/content.js";
import { mountPetView } from "../petview.js";
import { sfx } from "../audio.js";

function bubbleLines(m) {
  const keys = m === "happy"
    ? ["bubble.happy.1", "bubble.happy.2", "bubble.happy.3", "bubble.happy.4"]
    : ["bubble.okay.1", "bubble.okay.2", "bubble.okay.3", "bubble.okay.4"];
  return keys.map((k) => t(k));
}

export function renderHome(root, ctx) {
  const today = () => kstDate(now());

  root.innerHTML = `
    <div class="screen home-screen">
      <header class="top-bar">
        <div class="pet-title">
          <span class="pet-name" id="pet-name"></span>
          <span class="chip level-chip" id="level-chip"></span>
        </div>
        <div class="top-stats">
          <span class="chip coin-chip" id="coin-chip">🪙 0</span>
          <span class="chip streak-chip" id="streak-chip">🔥 0</span>
        </div>
      </header>

      <div class="pet-stage-wrap">
        <canvas id="pet-canvas" class="pet-canvas"></canvas>
        <div class="speech-bubble" id="speech-bubble" hidden></div>
      </div>

      <section class="card status-card">
        <div class="meter-row">
          <span class="meter-label">Lv <b id="lv-num">0</b></span>
          <div class="meter xp-meter"><div class="meter-fill xp-fill" id="xp-fill"></div></div>
          <span class="meter-value" id="xp-text"></span>
        </div>
      </section>

      <div class="action-row">
        <button class="btn btn-primary btn-big" id="study-btn">
          <span class="btn-label">${t("home.study")}</span>
          <span class="badge" id="due-badge" hidden></span>
        </button>
      </div>
    </div>
  `;

  const petView = mountPetView(root.querySelector("#pet-canvas"));
  const bubbleEl = root.querySelector("#speech-bubble");
  let bubbleTimer = null;

  function showBubble(text, ms = 2600) {
    bubbleEl.textContent = text;
    bubbleEl.hidden = false;
    clearTimeout(bubbleTimer);
    bubbleTimer = setTimeout(() => {
      bubbleEl.hidden = true;
    }, ms);
  }

  function refresh() {
    const s = getState();
    root.querySelector("#pet-name").textContent = s.pet.name;
    const stage = stageForLevel(s.pet.level);
    root.querySelector("#level-chip").textContent = `${t(`stage.${stage}`)} Lv.${s.pet.level}`;
    root.querySelector("#coin-chip").textContent = `🪙 ${s.economy.coins}`;
    root.querySelector("#streak-chip").textContent = `🔥 ${t("home.streakDays", { n: s.rewards.streak.current })}`;
    root.querySelector("#lv-num").textContent = s.pet.level;

    // XP bar within current level
    const base = xpForLevel(s.pet.level);
    const next = s.pet.level >= LEVEL_CAP ? null : xpForLevel(s.pet.level + 1);
    const xpFill = root.querySelector("#xp-fill");
    const xpText = root.querySelector("#xp-text");
    if (next === null) {
      xpFill.style.width = "100%";
      xpText.textContent = t("home.xpMax");
    } else {
      const pct = Math.max(0, Math.min(1, (s.pet.xp - base) / (next - base)));
      xpFill.style.width = `${Math.round(pct * 100)}%`;
      xpText.textContent = `${s.pet.xp - base}/${next - base}`;
    }

    // study badge: due + new available today
    const deck = buildDeck(ALL_CARDS, s.srs.cards, today(), s.srs.newToday);
    const badge = root.querySelector("#due-badge");
    const studyBtn = root.querySelector("#study-btn");
    if (deck.practice) {
      studyBtn.querySelector(".btn-label").textContent = t("home.practice");
      badge.hidden = true;
    } else {
      studyBtn.querySelector(".btn-label").textContent = t("home.study");
      badge.textContent = deck.cardIds.length;
      badge.hidden = deck.cardIds.length === 0;
    }
  }

  const offState = on("state:changed", refresh);
  refresh();

  // greeting bubble on entry
  const m0 = mood(getState(), today());
  setTimeout(() => {
    const lines = bubbleLines(m0);
    showBubble(lines[Math.floor(Math.random() * lines.length)]);
  }, 700);

  petView.onTap(() => {
    const m = mood(getState(), today());
    sfx.hop();
    petView.hop();
    const lines = bubbleLines(m);
    showBubble(lines[Math.floor(Math.random() * lines.length)]);
  });

  root.querySelector("#study-btn").addEventListener("click", () => {
    sfx.tap();
    ctx.go("review");
  });

  return () => {
    offState();
    clearTimeout(bubbleTimer);
    petView.destroy();
  };
}
