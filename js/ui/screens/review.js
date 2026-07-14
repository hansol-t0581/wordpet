// Review session: intro for new words, four question formats, in-session
// requeue, end-of-session payout summary.

import { getState } from "../../core/store.js";
import { now } from "../../core/clock.js";
import { kstDate } from "../../core/kst.js";
import { t } from "../../core/i18n.js";
import { getCard, ALL_CARDS } from "../../game/content.js";
import { mcOptions, tileLetters, tileMatch } from "../../game/deck.js";
import { startSession, pickFormat, answer, isComplete, completeSession } from "../../game/session.js";
import { sfx } from "../audio.js";
import { floatText, evolutionOverlay, unlockBanner } from "../fx.js";

export function renderReview(root, ctx) {
  const today = kstDate(now());
  const session = startSession(today);

  if (!session) {
    root.innerHTML = `
      <div class="screen review-screen">
        <div class="empty-state card">
          <div class="empty-emoji">🎉</div>
          <p>${t("review.empty")}</p>
          <button class="btn btn-primary" id="back-btn">${t("review.home")}</button>
        </div>
      </div>`;
    root.querySelector("#back-btn").addEventListener("click", () => ctx.go("home"));
    return () => {};
  }

  document.body.classList.add("no-nav");
  const introduced = new Set();
  let finished = false;

  root.innerHTML = `
    <div class="screen review-screen">
      <header class="review-top">
        <button class="icon-btn" id="quit-btn" aria-label="${t("review.quit")}">✕</button>
        <div class="progress-track"><div class="progress-fill" id="progress-fill"></div></div>
        <span class="progress-text" id="progress-text"></span>
      </header>
      ${session.practice ? `<div class="practice-banner">${t("review.practiceBanner")}</div>` : ""}
      <div class="question-area" id="question-area"></div>
    </div>
  `;

  const area = root.querySelector("#question-area");
  const progressFill = root.querySelector("#progress-fill");
  const progressText = root.querySelector("#progress-text");

  function updateProgress() {
    const pct = session.total === 0 ? 0 : (session.resolved / session.total) * 100;
    progressFill.style.width = `${pct}%`;
    progressText.textContent = `${session.resolved}/${session.total}`;
  }

  function quitModal() {
    const modal = document.createElement("div");
    modal.className = "modal-backdrop";
    modal.innerHTML = `
      <div class="modal card">
        <p>${t("review.quitTitle")}<br><small>${t("review.quitSub")}</small></p>
        <div class="modal-actions">
          <button class="btn btn-secondary" id="m-stay">${t("review.stay")}</button>
          <button class="btn btn-danger" id="m-quit">${t("review.quit")}</button>
        </div>
      </div>`;
    root.appendChild(modal);
    modal.querySelector("#m-stay").addEventListener("click", () => modal.remove());
    modal.querySelector("#m-quit").addEventListener("click", () => ctx.go("home"));
  }

  root.querySelector("#quit-btn").addEventListener("click", () => {
    sfx.tap();
    quitModal();
  });

  function renderNext() {
    updateProgress();
    if (isComplete(session)) {
      finish();
      return;
    }
    const cardId = session.queue[0];
    const card = getCard(cardId);
    if (!card) {
      // orphaned id (content changed) — skip it silently
      session.queue.shift();
      session.total -= 1;
      renderNext();
      return;
    }
    if (session.newCards.has(cardId) && !introduced.has(cardId)) {
      renderIntro(card);
    } else {
      renderQuestion(card);
    }
  }

  function renderIntro(card) {
    area.innerHTML = `
      <div class="card intro-card">
        <div class="intro-tag">${t("review.newWord")}</div>
        <div class="intro-en">${card.en}</div>
        <div class="intro-pos">${t(`pos.${card.pos}`)}</div>
        <div class="intro-kr">${card.kr}</div>
        ${card.cloze ? `<div class="intro-example">“${card.cloze.text.replace("___", `<b>${card.cloze.answer}</b>`)}”<br><small>${card.cloze.kr}</small></div>` : ""}
        <button class="btn btn-primary btn-big" id="intro-ok">${t("review.gotIt")}</button>
      </div>`;
    area.querySelector("#intro-ok").addEventListener("click", () => {
      sfx.tap();
      introduced.add(card.id);
      renderQuestion(card);
    });
  }

  function handleAnswer(card, pass, revealHtml) {
    const usedCloze = currentFormat === "cloze";
    const fb = answer(session, pass, today, usedCloze);
    updateProgress();

    if (pass) {
      sfx.correct();
      if (fb.xp > 0) floatText(progressText, `+${fb.xp} XP`, "float-xp");
    } else {
      sfx.wrong();
    }
    if (fb.leveled && !fb.evolved) sfx.levelup();

    // brief feedback, then continue (longer when the student needs to read the answer)
    const wait = pass ? 850 : 2100;
    if (!pass && revealHtml) {
      const reveal = document.createElement("div");
      reveal.className = "reveal-box";
      reveal.innerHTML = revealHtml + (session.practice ? "" : `<div class="requeue-note">${t("review.requeue")}</div>`);
      area.appendChild(reveal);
    }

    setTimeout(() => {
      for (const id of fb.unlocked) {
        sfx.unlock();
        unlockBanner(id);
      }
      if (fb.evolved) {
        sfx.evolve();
        evolutionOverlay(fb.evolved, renderNext);
      } else {
        renderNext();
      }
    }, wait);
  }

  let currentFormat = "mc-ek";

  function renderQuestion(card) {
    const entry = getState().srs.cards[card.id];
    currentFormat = pickFormat(card, entry, today);
    if (currentFormat === "mc-ek" || currentFormat === "mc-ke") {
      renderMC(card, currentFormat);
    } else if (currentFormat === "tile-speller") {
      renderTiles(card);
    } else if (currentFormat === "cloze") {
      renderCloze(card);
    } else {
      renderMC(card, "mc-ek");
    }
  }

  function renderMC(card, format) {
    const toKorean = format === "mc-ek";
    const prompt = toKorean ? card.en : card.kr;
    const field = toKorean ? "kr" : "en";
    const options = mcOptions(card, ALL_CARDS, today, field);
    const answerText = card[field];

    area.innerHTML = `
      <div class="q-prompt-block">
        <div class="q-instruction">${toKorean ? t("review.chooseMeaning") : t("review.chooseWord")}</div>
        <div class="q-word ${toKorean ? "" : "q-word-kr"}">${prompt}</div>
        <div class="q-pos">${t(`pos.${card.pos}`)}</div>
      </div>
      <div class="options" id="options"></div>`;

    const wrap = area.querySelector("#options");
    for (const opt of options) {
      const btn = document.createElement("button");
      btn.className = "btn option-btn";
      btn.textContent = opt;
      btn.addEventListener("click", () => {
        if (wrap.classList.contains("locked")) return;
        wrap.classList.add("locked");
        const pass = opt === answerText;
        btn.classList.add(pass ? "opt-correct" : "opt-wrong");
        if (!pass) {
          for (const b of wrap.children) {
            if (b.textContent === answerText) b.classList.add("opt-correct");
          }
        }
        handleAnswer(card, pass, pass ? null : `<b>${card.en}</b> = ${card.kr}`);
      });
      wrap.appendChild(btn);
    }
  }

  function renderTiles(card) {
    const letters = tileLetters(card, today);
    const answerLen = card.en.toLowerCase().replace(/[^a-z]/g, "").length;

    area.innerHTML = `
      <div class="q-prompt-block">
        <div class="q-instruction">${t("review.spellWord")}</div>
        <div class="q-word q-word-kr">${card.kr}</div>
        <div class="q-pos">${t(`pos.${card.pos}`)}</div>
      </div>
      <div class="tile-slots" id="tile-slots"></div>
      <div class="tile-bank" id="tile-bank"></div>
      <div class="tile-actions">
        <button class="btn btn-secondary" id="tile-back">${t("review.erase")}</button>
        <button class="btn btn-primary" id="tile-submit" disabled>${t("review.check")}</button>
      </div>`;

    const slotsEl = area.querySelector("#tile-slots");
    const bankEl = area.querySelector("#tile-bank");
    const submitBtn = area.querySelector("#tile-submit");
    const placed = []; // indices into letters[]

    for (let i = 0; i < answerLen; i++) {
      const slot = document.createElement("div");
      slot.className = "tile-slot";
      slotsEl.appendChild(slot);
    }
    letters.forEach((letter, i) => {
      const tile = document.createElement("button");
      tile.className = "tile";
      tile.textContent = letter;
      tile.dataset.idx = i;
      tile.addEventListener("click", () => {
        if (tile.disabled || placed.length >= answerLen || slotsEl.classList.contains("locked")) return;
        sfx.tap();
        placed.push(i);
        tile.disabled = true;
        syncSlots();
      });
      bankEl.appendChild(tile);
    });

    function syncSlots() {
      [...slotsEl.children].forEach((slot, i) => {
        slot.textContent = placed[i] !== undefined ? letters[placed[i]] : "";
        slot.classList.toggle("filled", placed[i] !== undefined);
      });
      submitBtn.disabled = placed.length !== answerLen;
    }

    area.querySelector("#tile-back").addEventListener("click", () => {
      if (slotsEl.classList.contains("locked")) return;
      const last = placed.pop();
      if (last === undefined) return;
      sfx.tap();
      bankEl.querySelector(`[data-idx="${last}"]`).disabled = false;
      syncSlots();
    });

    submitBtn.addEventListener("click", () => {
      if (slotsEl.classList.contains("locked")) return;
      slotsEl.classList.add("locked");
      submitBtn.disabled = true;
      const tapped = placed.map((i) => letters[i]).join("");
      const pass = tileMatch(tapped, card.en);
      slotsEl.classList.add(pass ? "slots-correct" : "slots-wrong");
      handleAnswer(card, pass, pass ? null : `${t("review.answerIs")}<b>${card.en}</b> = ${card.kr}`);
    });
  }

  function renderCloze(card) {
    const cz = card.cloze;
    const options = mcOptions(card, ALL_CARDS, today, "en");
    const sentence = cz.text.replace("___", `<span class="cloze-blank" id="cloze-blank">___</span>`);

    area.innerHTML = `
      <div class="q-prompt-block">
        <div class="q-instruction">${t("review.fillBlank")}</div>
        <div class="cloze-sentence">${sentence}</div>
        <div class="cloze-kr">${cz.kr}</div>
      </div>
      <div class="options" id="options"></div>`;

    const wrap = area.querySelector("#options");
    for (const opt of options) {
      const btn = document.createElement("button");
      btn.className = "btn option-btn";
      btn.textContent = opt;
      btn.addEventListener("click", () => {
        if (wrap.classList.contains("locked")) return;
        wrap.classList.add("locked");
        const pass = opt === card.en;
        btn.classList.add(pass ? "opt-correct" : "opt-wrong");
        const blank = area.querySelector("#cloze-blank");
        blank.textContent = cz.answer;
        blank.classList.add(pass ? "opt-correct" : "opt-wrong");
        if (!pass) {
          for (const b of wrap.children) {
            if (b.textContent === card.en) b.classList.add("opt-correct");
          }
        }
        handleAnswer(card, pass, pass ? null : `<b>${card.en}</b> = ${card.kr}`);
      });
      wrap.appendChild(btn);
    }
  }

  function finish() {
    if (finished) return;
    finished = true;
    const summary = completeSession(session, today);
    const s = getState();
    sfx.coin();

    area.innerHTML = `
      <div class="card summary-card">
        <div class="summary-emoji">${summary.practice ? "✨" : "🎉"}</div>
        <h2>${summary.practice ? t("review.practiceDone") : t("review.doneTitle")}</h2>
        <div class="summary-grid">
          <div class="summary-item"><span class="summary-num">+${summary.xp}</span><span class="summary-label">${t("review.xpLabel")}</span></div>
          <div class="summary-item"><span class="summary-num">+${summary.coins}</span><span class="summary-label">${t("review.coinLabel")}</span></div>
          <div class="summary-item"><span class="summary-num">${t("review.streakValue", { n: summary.streakNow })}</span><span class="summary-label">${t("review.streakLabel")}</span></div>
        </div>
        <div class="summary-sub">${summary.practice ? t("review.subCorrect", { c: session.correct, t: session.total }) : t("review.subFirstTry", { c: session.firstTryPasses, t: session.total })} · ${t("review.petHappy", { name: s.pet.name })}</div>
        <button class="btn btn-primary btn-big" id="done-btn">${t("review.home")}</button>
      </div>`;
    area.querySelector("#done-btn").addEventListener("click", () => ctx.go("home"));
  }

  renderNext();

  return () => {
    document.body.classList.remove("no-nav");
  };
}
