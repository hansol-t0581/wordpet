// Chiptune SFX, generated with Web Audio — no audio files. Master mute follows
// settings.sound. Context unlocks on first user gesture (mobile requirement).

import { getState } from "../core/store.js";

let ctx = null;

function ac() {
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    ctx = new AC();
  }
  if (ctx.state === "suspended") ctx.resume();
  return ctx;
}

/** Call once on the first user gesture to unlock audio on iOS. */
export function unlockAudio() {
  ac();
}

function tone(freq, { at = 0, dur = 0.12, type = "square", vol = 0.16, slide = 0 } = {}) {
  const a = ac();
  if (!a) return;
  try {
    if (!getState().player.settings.sound) return;
  } catch {
    return;
  }
  const t0 = a.currentTime + at;
  const osc = a.createOscillator();
  const gain = a.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t0);
  if (slide) osc.frequency.exponentialRampToValueAtTime(Math.max(30, freq + slide), t0 + dur);
  gain.gain.setValueAtTime(vol, t0);
  gain.gain.exponentialRampToValueAtTime(0.001, t0 + dur);
  osc.connect(gain).connect(a.destination);
  osc.start(t0);
  osc.stop(t0 + dur + 0.02);
}

export const sfx = {
  tap() {
    tone(660, { dur: 0.05, vol: 0.08 });
  },
  correct() {
    tone(660, { dur: 0.09 });
    tone(880, { at: 0.09, dur: 0.14 });
  },
  wrong() {
    tone(200, { dur: 0.18, type: "sawtooth", vol: 0.1 });
    tone(150, { at: 0.12, dur: 0.2, type: "sawtooth", vol: 0.08 });
  },
  feed() {
    tone(520, { dur: 0.07, type: "triangle", vol: 0.18 });
    tone(390, { at: 0.09, dur: 0.07, type: "triangle", vol: 0.18 });
    tone(520, { at: 0.18, dur: 0.07, type: "triangle", vol: 0.16 });
  },
  coin() {
    tone(990, { dur: 0.06, vol: 0.1 });
    tone(1320, { at: 0.06, dur: 0.16, vol: 0.1 });
  },
  levelup() {
    tone(523, { dur: 0.09 });
    tone(659, { at: 0.09, dur: 0.09 });
    tone(784, { at: 0.18, dur: 0.09 });
    tone(1047, { at: 0.27, dur: 0.22 });
  },
  evolve() {
    tone(392, { dur: 0.12, type: "triangle", vol: 0.2 });
    tone(523, { at: 0.12, dur: 0.12, type: "triangle", vol: 0.2 });
    tone(659, { at: 0.24, dur: 0.12, type: "triangle", vol: 0.2 });
    tone(784, { at: 0.36, dur: 0.14 });
    tone(1047, { at: 0.5, dur: 0.3 });
    tone(1319, { at: 0.66, dur: 0.4, vol: 0.12 });
  },
  gachaRoll() {
    for (let i = 0; i < 6; i++) tone(300 + i * 60, { at: i * 0.07, dur: 0.04, vol: 0.07 });
  },
  unlock() {
    tone(784, { dur: 0.1, type: "triangle", vol: 0.18 });
    tone(988, { at: 0.1, dur: 0.1, type: "triangle", vol: 0.18 });
    tone(1175, { at: 0.2, dur: 0.24, type: "triangle", vol: 0.18 });
  },
  wake() {
    tone(440, { dur: 0.1, type: "triangle", slide: 220 });
    tone(660, { at: 0.12, dur: 0.18, type: "triangle" });
  },
  hop() {
    tone(500, { dur: 0.08, type: "triangle", vol: 0.1, slide: 300 });
  },
};
