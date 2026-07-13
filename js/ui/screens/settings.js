// Settings: pet name, exam mode (시험 기간), sound, save export/import, reset.

import { getState, update } from "../../core/store.js";
import { exportSave, importSave, wipeSave, persist } from "../../core/save.js";
import { initStore } from "../../core/store.js";
import { now } from "../../core/clock.js";
import { kstDate, addDays } from "../../core/kst.js";
import { EXAM_MODE_MAX_DAYS } from "../../game/rewards.js";
import { sfx } from "../audio.js";
import { toast } from "../fx.js";

export function renderSettings(root, ctx) {
  const s = getState();
  const today = kstDate(now());
  const maxExam = addDays(today, EXAM_MODE_MAX_DAYS);

  root.innerHTML = `
    <div class="screen settings-screen">
      <header class="screen-header"><h1>⚙️ 설정</h1></header>

      <section class="card">
        <h2 class="section-title">🏷️ 펫 이름</h2>
        <div class="setting-row">
          <input type="text" id="name-input" maxlength="8" value="${s.pet.name}" />
          <button class="btn btn-secondary" id="name-save">저장</button>
        </div>
      </section>

      <section class="card">
        <h2 class="section-title">📝 시험 기간 모드</h2>
        <p class="setting-desc">시험 공부하는 동안 연속 학습이 끊기지 않아요. (최대 2주)</p>
        <div class="setting-row">
          <input type="date" id="exam-input" min="${today}" max="${maxExam}" value="${s.player.settings.examModeUntil || ""}" />
          <button class="btn btn-secondary" id="exam-save">설정</button>
        </div>
        <div id="exam-status" class="setting-status"></div>
      </section>

      <section class="card">
        <h2 class="section-title">🔊 소리</h2>
        <div class="setting-row">
          <span class="setting-desc" style="margin:0">효과음</span>
          <button class="btn btn-secondary" id="sound-toggle"></button>
        </div>
      </section>

      <section class="card">
        <h2 class="section-title">💾 저장 데이터</h2>
        <p class="setting-desc">폰을 바꾸거나 데이터가 걱정될 때, 코드를 복사해 보관하세요.</p>
        <div class="setting-col">
          <button class="btn btn-secondary" id="export-btn">내보내기 (복사)</button>
          <textarea id="import-text" rows="2" placeholder="VP1. 으로 시작하는 코드를 붙여넣으세요"></textarea>
          <button class="btn btn-secondary" id="import-btn">가져오기</button>
        </div>
      </section>

      <section class="card danger-card">
        <h2 class="section-title">🗑️ 처음부터 시작</h2>
        <p class="setting-desc">모든 진행 상황이 사라져요. 되돌릴 수 없어요!</p>
        <button class="btn btn-danger" id="reset-btn">전체 초기화</button>
      </section>

      <p class="about-note">단어펫 v1.0 · 한솔 선생님의 영어 교실 🌱<br>공부한 만큼만 자라는 펫 — 과금도, 광고도 없어요.</p>
    </div>
  `;

  function refreshExamStatus() {
    const cur = getState().player.settings.examModeUntil;
    const statusEl = root.querySelector("#exam-status");
    if (cur) {
      statusEl.innerHTML = `현재 <b>${cur}</b>까지 시험 기간 모드예요. <button class="link-btn" id="exam-clear">해제</button>`;
      statusEl.querySelector("#exam-clear").addEventListener("click", () => {
        update((st) => {
          st.player.settings.examModeUntil = null;
        });
        toast("시험 기간 모드를 해제했어요");
        refreshExamStatus();
      });
    } else {
      statusEl.textContent = "";
    }
  }

  function refreshSound() {
    root.querySelector("#sound-toggle").textContent = getState().player.settings.sound ? "🔊 켜짐" : "🔇 꺼짐";
  }

  root.querySelector("#name-save").addEventListener("click", () => {
    const name = root.querySelector("#name-input").value.trim();
    if (!name) return;
    update((st) => {
      st.pet.name = name;
    });
    sfx.tap();
    toast(`이름을 ${name}(으)로 바꿨어요!`, { icon: "🏷️" });
  });

  root.querySelector("#exam-save").addEventListener("click", () => {
    const val = root.querySelector("#exam-input").value;
    if (!val || val < today || val > maxExam) {
      toast("오늘부터 2주 안의 날짜를 골라 주세요", { icon: "📅" });
      return;
    }
    update((st) => {
      st.player.settings.examModeUntil = val;
    });
    sfx.tap();
    toast(`${val}까지 시험 기간 모드! 공부 화이팅!`, { icon: "📝" });
    refreshExamStatus();
  });

  root.querySelector("#sound-toggle").addEventListener("click", () => {
    update((st) => {
      st.player.settings.sound = !st.player.settings.sound;
    });
    refreshSound();
    sfx.tap();
  });

  root.querySelector("#export-btn").addEventListener("click", async () => {
    const code = exportSave(getState());
    try {
      await navigator.clipboard.writeText(code);
      toast("저장 코드를 복사했어요! 메모장에 붙여넣어 보관하세요", { icon: "📋" });
    } catch {
      const ta = root.querySelector("#import-text");
      ta.value = code;
      ta.select();
      toast("코드를 아래 칸에 넣었어요. 길게 눌러 복사하세요", { icon: "📋" });
    }
  });

  root.querySelector("#import-btn").addEventListener("click", () => {
    const text = root.querySelector("#import-text").value;
    const loaded = importSave(text, now());
    if (!loaded) {
      toast("코드를 읽지 못했어요. VP1. 으로 시작하는 전체 코드인지 확인해 주세요", { icon: "⚠️" });
      return;
    }
    initStore(loaded);
    persist(loaded);
    toast("저장 데이터를 불러왔어요!", { icon: "✅" });
    ctx.go("home");
  });

  let resetArmed = false;
  root.querySelector("#reset-btn").addEventListener("click", (e) => {
    if (!resetArmed) {
      resetArmed = true;
      e.currentTarget.textContent = "정말 초기화할까요? 한 번 더 누르면 삭제!";
      setTimeout(() => {
        resetArmed = false;
        const btn = root.querySelector("#reset-btn");
        if (btn) btn.textContent = "전체 초기화";
      }, 4000);
      return;
    }
    wipeSave();
    location.reload();
  });

  refreshExamStatus();
  refreshSound();

  return () => {};
}
