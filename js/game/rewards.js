// Streak, grace, exam mode, milestone unlocks (systems.md §5–6).

import { addDays, diffDays, isoWeekId } from "../core/kst.js";

export const GRACE_PER_WEEK = 2;
export const EXAM_MODE_MAX_DAYS = 14;

function examCovers(s, date) {
  const until = s.player.settings.examModeUntil;
  return until !== null && date <= until;
}

/**
 * Boot-time reconciliation: walk missed days since lastStudyDate (exclusive)
 * up to yesterday; exam days are ignored, grace days consumed, else streak → 0.
 * Also resets daily counters and auto-clears expired exam mode.
 */
export function reconcile(s, today) {
  if (s.srs.lastCounterDate !== today) {
    s.srs.newToday = 0;
    s.srs.practiceCardsToday = 0;
    s.srs.lastCounterDate = today;
  }

  const streak = s.rewards.streak;
  const last = streak.lastStudyDate;
  if (last !== null && diffDays(last, today) > 1) {
    let day = addDays(last, 1);
    while (day < today) {
      if (!examCovers(s, day)) {
        const week = isoWeekId(day);
        if (week !== streak.weekId) {
          streak.weekId = week;
          streak.graceUsedThisWeek = 0;
        }
        if (streak.graceUsedThisWeek < GRACE_PER_WEEK) {
          streak.graceUsedThisWeek += 1;
        } else {
          streak.current = 0;
          break;
        }
      }
      day = addDays(day, 1);
    }
  }

  // keep the grace-week window current
  const thisWeek = isoWeekId(today);
  if (streak.weekId !== thisWeek) {
    streak.weekId = thisWeek;
    streak.graceUsedThisWeek = 0;
  }

  // exam mode auto-clears past its date
  const until = s.player.settings.examModeUntil;
  if (until !== null && today > until) {
    s.player.settings.examModeUntil = null;
  }
}

/** Called when today's first session completes. Extends the streak by 1. */
export function markStudied(s, today) {
  const streak = s.rewards.streak;
  if (streak.lastStudyDate === today) return;
  streak.current += 1;
  streak.best = Math.max(streak.best, streak.current);
  streak.lastStudyDate = today;
}

// --- Milestones (deterministic, table visible in-app; cosmetic only) ---

export const MILESTONES = [
  { id: "nametag", condition: "알에서 부화하기", reached: (s) => s.pet.level >= 1 },
  { id: "scarf", condition: "7일 연속 학습", reached: (s) => s.rewards.streak.best >= 7 },
  { id: "hat", condition: "30일 연속 학습", reached: (s) => s.rewards.streak.best >= 30 },
  { id: "glasses", condition: "정답 100개 달성", reached: (s) => s.rewards.totals.correctAllTime >= 100 },
  { id: "crown", condition: "정답 500개 달성", reached: (s) => s.rewards.totals.correctAllTime >= 500 },
  { id: "backpack", condition: "청소년기 도달 (Lv.5)", reached: (s) => s.pet.level >= 5 },
  { id: "goldmedal", condition: "어른 도달 (Lv.10)", reached: (s) => s.pet.level >= 10 },
  { id: "pencil", condition: "첫 문장 빈칸 세션 완료", reached: (s) => s.rewards.clozeSessionDone },
];

/** Evaluate all milestones; returns ids newly unlocked (and records them). */
export function checkMilestones(s) {
  const fresh = [];
  for (const m of MILESTONES) {
    if (!s.rewards.unlocked.includes(m.id) && m.reached(s)) {
      s.rewards.unlocked.push(m.id);
      fresh.push(m.id);
    }
  }
  return fresh;
}
