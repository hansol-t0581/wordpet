// Persistence: versioned JSON in localStorage, sequential migrations,
// VP1.-prefixed base64 export/import (architecture.md §3.1, §3.3).

import { defaultSave } from "../game/state.js";

const KEY = "vp.save";

// index N migrates schemaVersion N+1 → N+2
const migrations = [
  // v1 → v2: feeding mechanic removed; UI language setting added. Saves from
  // the Korean-only build pin themselves to Korean — the English default that
  // arrived in v3 is for new installs, not a language change under students.
  (raw) => {
    if (raw.pet && typeof raw.pet === "object") {
      delete raw.pet.fullness;
      delete raw.pet.fullnessZeroAt;
      delete raw.pet.dormant;
      delete raw.pet.food;
      delete raw.pet.lastIdleFoodAt;
    }
    if (raw.player && typeof raw.player === "object") {
      if (!raw.player.settings || typeof raw.player.settings !== "object") raw.player.settings = {};
      if (!raw.player.settings.lang) raw.player.settings.lang = "ko";
    }
    return raw;
  },
  // v2 → v3: exam mode removed.
  (raw) => {
    if (raw.player && raw.player.settings) delete raw.player.settings.examModeUntil;
    return raw;
  },
];

export const CURRENT_SCHEMA = migrations.length + 1;

function migrate(raw) {
  let v = typeof raw.schemaVersion === "number" ? raw.schemaVersion : 1;
  while (v < CURRENT_SCHEMA) {
    try {
      localStorage.setItem(`vp.backup.${v}`, JSON.stringify(raw));
    } catch {
      /* backup is best-effort */
    }
    raw = migrations[v - 1](raw);
    v++;
    raw.schemaVersion = v;
  }
  return raw;
}

/** Deep-merge loaded data over defaults so missing keys heal and unknown keys survive. */
function mergeOverDefaults(defaults, loaded) {
  if (loaded === undefined) return defaults;
  if (
    defaults !== null && typeof defaults === "object" && !Array.isArray(defaults) &&
    loaded !== null && typeof loaded === "object" && !Array.isArray(loaded)
  ) {
    const out = { ...loaded };
    for (const k of Object.keys(defaults)) {
      out[k] = mergeOverDefaults(defaults[k], loaded[k]);
    }
    return out;
  }
  return loaded;
}

export function load(nowMs) {
  let raw = null;
  try {
    const text = localStorage.getItem(KEY);
    if (text) raw = JSON.parse(text);
  } catch {
    raw = null;
  }
  if (!raw || typeof raw !== "object") return defaultSave(nowMs);
  return mergeOverDefaults(defaultSave(nowMs), migrate(raw));
}

export function persist(s) {
  try {
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    /* storage full/unavailable — nothing sensible to do offline */
  }
}

export function exportSave(s) {
  const json = JSON.stringify(s);
  return "VP1." + btoa(String.fromCharCode(...new TextEncoder().encode(json)));
}

export function importSave(text, nowMs) {
  try {
    const trimmed = text.trim();
    if (!trimmed.startsWith("VP1.")) return null;
    const bytes = Uint8Array.from(atob(trimmed.slice(4)), (c) => c.charCodeAt(0));
    const raw = JSON.parse(new TextDecoder().decode(bytes));
    if (!raw || typeof raw !== "object" || !raw.pet || !raw.srs) return null;
    return mergeOverDefaults(defaultSave(nowMs), migrate(raw));
  } catch {
    return null;
  }
}

export function wipeSave() {
  localStorage.removeItem(KEY);
}
