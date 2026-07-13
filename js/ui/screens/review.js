// Review session: intro for new words, four question formats, in-session
// requeue, end-of-session payout summary.

import { getState } from "../../core/store.js";
import { now } from "../../core/clock.js";
import { kstDate } from "../../core/kst.js";
import { getCard, ALL_CARDS } from "../../game/content.js";
import { mcOptions, tileLetters, tileMatch } from "../../game/deck.js";
import { startSession, pickFormat, answer, isComplete, completeSession } from "../../game/session.js";
import { sfx } from "../audio.js";
import { floatText, evolutionOverlay, unlockBanner } from "../fx.js";

const POS_LABEL = { n: "명사", v: "동사", adj: "형용사", adv: "부사" };

export function renderReview(root, ctx) {
  const today = kstDate(now());
  const session = startSession(today);

  if (!session) {
    root.innerHTML = `
      <div class="screen review-screen">
        <div class="empty-state card">
          <div class="empty-emoji">🎉</div>
          <p>오늘은 더 공부할 카드가 없어요.<br>내일 다시 만나요!</p>
          <button class="btn btn-primary" id="back-btn">홈으로</button>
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
        <button class="icon-btn" id="quit-btn" aria-label="그만하기">✕</button>
        <div class="progress-track"><div class="progress-fill" id="progress-fill"></div></div>
        <span class="progress-text" id="progress-text"></span>
      </header>
      ${session.practice ? `<div class="practice-banner">✨ 연습 모드 — 오늘 복습은 끝났어요! (보너스 경험치는 하루 10장까지)</div>` : ""}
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
        <p>세션을 그만할까요?<br><small>지금까지 얻은 경험치는 저장돼요.</small></p>
        <div class="modal-actions">
          <button class="btn btn-secondary" id="m-stay">계속하기</button>
          <button class="btn btn-danger" id="m-quit">그만하기</button>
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
        <div class="intro-tag">✨ 새 단어</div>
        <div class="intro-en">${card.en}</div>
        <div class="intro-pos">${POS_LABEL[card.pos] || card.pos}</div>
        <div class="intro-kr">${card.kr}</div>
        ${card.cloze ? `<div class="intro-example">“${card.cloze.text.replace("___", `<b>${card.cloze.answer}</b>`)}”<br><small>${card.cloze.kr}</small></div>` : ""}
        <button class="btn btn-primary btn-big" id="intro-ok">외웠어요!</button>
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
      reveal.innerHTML = revealHtml + (session.practice ? "" : `<div class="requeue-note">이 카드는 잠시 후 다시 나와요</div>`);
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
        <div class="q-instruction">${toKorean ? "알맞은 뜻을 고르세요" : "알맞은 영어 단어를 고르세요"}</div>
        <div class="q-word ${toKorean ? "" : "q-word-kr"}">${prompt}</div>
        <div class="q-pos">${POS_LABEL[card.pos] || ""}</div>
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
        <div class="q-instruction">글자를 눌러 영어 단어를 완성하세요</div>
        <div class="q-word q-word-kr">${card.kr}</div>
        <div class="q-pos">${POS_LABEL[card.pos] || ""}</div>
      </div>
      <div class="tile-slots" id="tile-slots"></div>
      <div class="tile-bank" id="tile-bank"></div>
      <div class="tile-actions">
        <button class="btn btn-secondary" id="tile-back">⌫ 지우기</button>
        <button class="btn btn-primary" id="tile-submit" disabled>확인</button>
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
      handleAnswer(card, pass, pass ? null : `정답: <b>${card.en}</b> = ${card.kr}`);
    });
  }

  function renderCloze(card) {
    const cz = card.cloze;
    const options = mcOptions(card, ALL_CARDS, today, "en");
    const sentence = cz.text.replace("___", `<span class="cloze-blank" id="cloze-blank">___</span>`);

    area.innerHTML = `
      <div class="q-prompt-block">
        <div class="q-instruction">빈칸에 알맞은 단어를 고르세요</div>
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
        <h2>${summary.practice ? "연습 완료!" : "오늘의 학습 완료!"}</h2>
        <div class="summary-grid">
          <div class="summary-item"><span class="summary-num">+${summary.xp}</span><span class="summary-label">경험치</span></div>
          <div class="summary-item"><span class="summary-num">+${summary.coins}</span><span class="summary-label">🪙 코인</span></div>
          <div class="summary-item"><span class="summary-num">+${summary.food}</span><span class="summary-label">🍖 먹이</span></div>
          <div class="summary-item"><span class="summary-num">${summary.streakNow}일</span><span class="summary-label">🔥 연속 학습</span></div>
        </div>
        <div class="summary-sub">${summary.practice ? `${session.correct}/${session.total} 정답` : `${session.firstTryPasses}/${session.total} 한 번에 정답`} · ${s.pet.name}(이)가 기뻐해요!</div>
        <button class="btn btn-primary btn-big" id="done-btn">홈으로</button>
      </div>`;
    area.querySelector("#done-btn").addEventListener("click", () => ctx.go("home"));
  }

  renderNext();

  return () => {
    document.body.classList.remove("no-nav");
  };
}
