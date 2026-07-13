// Home: the pet, its needs, and the door into today's session.

import { getState, update } from "../../core/store.js";
import { on } from "../../core/events.js";
import { now } from "../../core/clock.js";
import { kstDate } from "../../core/kst.js";
import { feed, mood, xpForLevel, LEVEL_CAP, stageForLevel, FOOD_MAX } from "../../game/pet.js";
import { buildDeck } from "../../game/deck.js";
import { ALL_CARDS } from "../../game/content.js";
import { mountPetView } from "../petview.js";
import { sfx } from "../audio.js";
import { toast, floatText, STAGE_LABEL } from "../fx.js";

const BUBBLES = {
  happy: ["오늘도 최고예요!", "공부 재밌었어요!", "헤헤, 기분 좋아요~", "같이 놀아요!"],
  okay: ["안녕하세요!", "오늘도 화이팅!", "단어 배우러 갈까요?", "심심해요~ 놀아 줘요!"],
  sleepy: ["배가 좀 고파요...", "간식 시간인가요?", "냠냠... 먹이 주세요~"],
  wilted: ["배고파요... 🥺", "힘이 없어요...", "먹이가 필요해요..."],
  sleeping: ["쿨쿨... 먹이를 주면 일어나요"],
};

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
        <div class="meter-row">
          <span class="meter-label">🍖</span>
          <div class="meter full-meter"><div class="meter-fill full-fill" id="full-fill"></div></div>
          <span class="meter-value" id="food-count"></span>
        </div>
      </section>

      <div class="action-row">
        <button class="btn btn-primary btn-big" id="study-btn">
          <span class="btn-label">📚 학습하기</span>
          <span class="badge" id="due-badge" hidden></span>
        </button>
        <button class="btn btn-secondary btn-big" id="feed-btn">🍖 먹이 주기</button>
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
    root.querySelector("#level-chip").textContent = `${STAGE_LABEL[stage]} Lv.${s.pet.level}`;
    root.querySelector("#coin-chip").textContent = `🪙 ${s.economy.coins}`;
    root.querySelector("#streak-chip").textContent = `🔥 ${s.rewards.streak.current}일`;
    root.querySelector("#lv-num").textContent = s.pet.level;

    // XP bar within current level
    const base = xpForLevel(s.pet.level);
    const next = s.pet.level >= LEVEL_CAP ? null : xpForLevel(s.pet.level + 1);
    const xpFill = root.querySelector("#xp-fill");
    const xpText = root.querySelector("#xp-text");
    if (next === null) {
      xpFill.style.width = "100%";
      xpText.textContent = "MAX";
    } else {
      const pct = Math.max(0, Math.min(1, (s.pet.xp - base) / (next - base)));
      xpFill.style.width = `${Math.round(pct * 100)}%`;
      xpText.textContent = `${s.pet.xp - base}/${next - base}`;
    }

    const fullFill = root.querySelector("#full-fill");
    fullFill.style.width = `${Math.round(s.pet.fullness)}%`;
    fullFill.classList.toggle("low", s.pet.fullness < 25);
    root.querySelector("#food-count").textContent = `먹이 ${s.pet.food}/${FOOD_MAX}`;

    const feedBtn = root.querySelector("#feed-btn");
    feedBtn.disabled = s.pet.food <= 0 || (s.pet.fullness >= 100 && !s.pet.dormant);
    feedBtn.textContent = s.pet.dormant ? "🍖 깨우기" : `🍖 먹이 주기 (${s.pet.food})`;

    // study badge: due + new available today
    const deck = buildDeck(ALL_CARDS, s.srs.cards, today(), s.srs.newToday);
    const badge = root.querySelector("#due-badge");
    const studyBtn = root.querySelector("#study-btn");
    if (deck.practice) {
      studyBtn.querySelector(".btn-label").textContent = "📚 복습 연습";
      badge.hidden = true;
    } else {
      studyBtn.querySelector(".btn-label").textContent = "📚 학습하기";
      badge.textContent = deck.cardIds.length;
      badge.hidden = deck.cardIds.length === 0;
    }
  }

  const offState = on("state:changed", refresh);
  refresh();

  // greeting bubble on entry
  const s0 = getState();
  const m0 = mood(s0, today());
  setTimeout(() => {
    const lines = BUBBLES[m0] || BUBBLES.okay;
    showBubble(lines[Math.floor(Math.random() * lines.length)]);
  }, 700);

  petView.onTap(() => {
    const s = getState();
    const m = mood(s, today());
    if (m === "sleeping") {
      showBubble(BUBBLES.sleeping[0]);
      return;
    }
    sfx.hop();
    petView.hop();
    const lines = BUBBLES[m] || BUBBLES.okay;
    showBubble(lines[Math.floor(Math.random() * lines.length)]);
  });

  root.querySelector("#feed-btn").addEventListener("click", (e) => {
    let result = null;
    update((s) => {
      result = feed(s);
    });
    if (!result || !result.fed) return;
    if (result.woke) {
      sfx.wake();
      petView.celebrate();
      toast("다시 만나서 반가워요!", { icon: "🌿" });
      showBubble("잘 잤어요! 고마워요!");
    } else {
      sfx.feed();
      petView.hearts();
      petView.hop();
      floatText(e.currentTarget, "냠냠!", "float-heart");
    }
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
