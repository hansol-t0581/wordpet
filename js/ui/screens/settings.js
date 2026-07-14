// Settings: pet name, UI language (KO/EN), exam mode (시험 기간), sound,
// save export/import, reset.

import { getState, update } from "../../core/store.js";
import { exportSave, importSave, wipeSave, persist } from "../../core/save.js";
import { initStore } from "../../core/store.js";
import { emit } from "../../core/events.js";
import { now } from "../../core/clock.js";
import { kstDate, addDays } from "../../core/kst.js";
import { t, getLang } from "../../core/i18n.js";
import { EXAM_MODE_MAX_DAYS } from "../../game/rewards.js";
import { sfx } from "../audio.js";
import { toast } from "../fx.js";

export function renderSettings(root, ctx) {
  const s = getState();
  const today = kstDate(now());
  const maxExam = addDays(today, EXAM_MODE_MAX_DAYS);

  root.innerHTML = `
    <div class="screen settings-screen">
      <header class="screen-header"><h1>${t("settings.title")}</h1></header>

      <section class="card">
        <h2 class="section-title">${t("settings.petName")}</h2>
        <div class="setting-row">
          <input type="text" id="name-input" maxlength="8" value="${s.pet.name}" />
          <button class="btn btn-secondary" id="name-save">${t("settings.save")}</button>
        </div>
      </section>

      <section class="card">
        <h2 class="section-title">${t("settings.language")}</h2>
        <div class="setting-row lang-row">
          <button class="btn btn-secondary lang-btn" id="lang-ko" data-lang="ko">🇰🇷 한국어</button>
          <button class="btn btn-secondary lang-btn" id="lang-en" data-lang="en">🇬🇧 English</button>
        </div>
      </section>

      <section class="card">
        <h2 class="section-title">${t("settings.exam")}</h2>
        <p class="setting-desc">${t("settings.examDesc")}</p>
        <div class="setting-row">
          <input type="date" id="exam-input" min="${today}" max="${maxExam}" value="${s.player.settings.examModeUntil || ""}" />
          <button class="btn btn-secondary" id="exam-save">${t("settings.examSet")}</button>
        </div>
        <div id="exam-status" class="setting-status"></div>
      </section>

      <section class="card">
        <h2 class="section-title">${t("settings.sound")}</h2>
        <div class="setting-row">
          <span class="setting-desc" style="margin:0">${t("settings.soundFx")}</span>
          <button class="btn btn-secondary" id="sound-toggle"></button>
        </div>
      </section>

      <section class="card">
        <h2 class="section-title">${t("settings.data")}</h2>
        <p class="setting-desc">${t("settings.dataDesc")}</p>
        <div class="setting-col">
          <button class="btn btn-secondary" id="export-btn">${t("settings.export")}</button>
          <textarea id="import-text" rows="2" placeholder="${t("settings.importPlaceholder")}"></textarea>
          <button class="btn btn-secondary" id="import-btn">${t("settings.import")}</button>
        </div>
      </section>

      <section class="card danger-card">
        <h2 class="section-title">${t("settings.reset")}</h2>
        <p class="setting-desc">${t("settings.resetDesc")}</p>
        <button class="btn btn-danger" id="reset-btn">${t("settings.resetBtn")}</button>
      </section>

      <p class="about-note">${t("settings.about")}</p>
    </div>
  `;

  function refreshLang() {
    const cur = getLang();
    for (const btn of root.querySelectorAll(".lang-btn")) {
      btn.classList.toggle("lang-active", btn.dataset.lang === cur);
    }
  }

  for (const btn of root.querySelectorAll(".lang-btn")) {
    btn.addEventListener("click", () => {
      const lang = btn.dataset.lang;
      if (lang === getLang()) return;
      update((st) => {
        st.player.settings.lang = lang;
      });
      sfx.tap();
      emit("lang:changed", { lang }); // app.js re-labels nav and re-renders
      toast(t("settings.langChanged"), { icon: "🌐" });
    });
  }

  function refreshExamStatus() {
    const cur = getState().player.settings.examModeUntil;
    const statusEl = root.querySelector("#exam-status");
    if (cur) {
      statusEl.innerHTML = `${t("settings.examStatus", { date: cur })} <button class="link-btn" id="exam-clear">${t("settings.examClear")}</button>`;
      statusEl.querySelector("#exam-clear").addEventListener("click", () => {
        update((st) => {
          st.player.settings.examModeUntil = null;
        });
        toast(t("settings.examCleared"));
        refreshExamStatus();
      });
    } else {
      statusEl.textContent = "";
    }
  }

  function refreshSound() {
    root.querySelector("#sound-toggle").textContent = getState().player.settings.sound ? t("settings.soundOn") : t("settings.soundOff");
  }

  root.querySelector("#name-save").addEventListener("click", () => {
    const name = root.querySelector("#name-input").value.trim();
    if (!name) return;
    update((st) => {
      st.pet.name = name;
    });
    sfx.tap();
    toast(t("settings.nameChanged", { name }), { icon: "🏷️" });
  });

  root.querySelector("#exam-save").addEventListener("click", () => {
    const val = root.querySelector("#exam-input").value;
    if (!val || val < today || val > maxExam) {
      toast(t("settings.examInvalid"), { icon: "📅" });
      return;
    }
    update((st) => {
      st.player.settings.examModeUntil = val;
    });
    sfx.tap();
    toast(t("settings.examOn", { date: val }), { icon: "📝" });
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
      toast(t("settings.exportOk"), { icon: "📋" });
    } catch {
      const ta = root.querySelector("#import-text");
      ta.value = code;
      ta.select();
      toast(t("settings.exportFallback"), { icon: "📋" });
    }
  });

  root.querySelector("#import-btn").addEventListener("click", () => {
    const text = root.querySelector("#import-text").value;
    const loaded = importSave(text, now());
    if (!loaded) {
      toast(t("settings.importFail"), { icon: "⚠️" });
      return;
    }
    initStore(loaded);
    persist(loaded);
    emit("lang:changed", { lang: loaded.player.settings.lang }); // imported save may use the other language
    toast(t("settings.importOk"), { icon: "✅" });
    ctx.go("home");
  });

  let resetArmed = false;
  root.querySelector("#reset-btn").addEventListener("click", (e) => {
    if (!resetArmed) {
      resetArmed = true;
      e.currentTarget.textContent = t("settings.resetConfirm");
      setTimeout(() => {
        resetArmed = false;
        const btn = root.querySelector("#reset-btn");
        if (btn) btn.textContent = t("settings.resetBtn");
      }, 4000);
      return;
    }
    wipeSave();
    location.reload();
  });

  refreshLang();
  refreshExamStatus();
  refreshSound();

  return () => {};
}
