// SRS-Lite scheduler (systems.md §4). The 10 test vectors are LAW.

import { addDays } from "../core/kst.js";

export const EASE_START = 2.5;
export const EASE_FLOOR = 1.3;
export const EASE_STEP = 0.2;
export const INTERVAL_CAP = 180;

/**
 * Apply one answer to a card's schedule.
 * `entry` undefined = NEW card (no schedule until first PASS).
 * Returns the new entry, or null when a NEW card FAILs (still no entry).
 */
export function answerCard(entry, pass, today) {
  if (!entry) {
    if (!pass) return null; // NEW + FAIL: requeue in session, no entry yet
    return { reps: 1, interval: 1, ease: EASE_START, due: addDays(today, 1), lapses: 0 };
  }
  if (!pass) {
    return {
      reps: 1,
      interval: 1,
      ease: Math.max(EASE_FLOOR, entry.ease - EASE_STEP),
      due: addDays(today, 1),
      lapses: entry.lapses + 1,
    };
  }
  if (entry.reps === 1) {
    return { ...entry, reps: 2, interval: 3, due: addDays(today, 3) };
  }
  // reps ≥ 2: interval = min(180, max(interval+1, roundHalfUp(interval × ease)))
  const interval = Math.min(INTERVAL_CAP, Math.max(entry.interval + 1, Math.round(entry.interval * entry.ease)));
  return { ...entry, reps: entry.reps + 1, interval, due: addDays(today, interval) };
}

export function isDue(entry, today) {
  return !!entry && entry.due <= today;
}
