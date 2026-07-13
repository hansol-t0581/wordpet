// State container: single source of truth, one-way flow.
// UI calls domain functions → domain mutates via update() → "state:changed" fires.

import { emit } from "./events.js";
import { persist } from "./save.js";

let state = null;

export function initStore(s) {
  state = s;
}

export function getState() {
  if (!state) throw new Error("store not initialized");
  return state;
}

export function update(fn) {
  const s = getState();
  fn(s);
  persist(s);
  emit("state:changed");
}
