// Pet math (systems.md §3). Numbers here are LAW.
// Feeding/fullness/dormancy removed 2026-07-14: the pet grows (and is happy)
// from daily practice alone — no upkeep, no decay, nothing to lose.

// --- Growth (systems.md §3) ---

export const LEVEL_CAP = 10;
export const HATCH_XP = 50;

/** XP needed to go from level n to n+1. */
export function xpToNext(n) {
  return n === 0 ? HATCH_XP : 60 + 40 * n;
}

/** Cumulative XP required to reach a level. L10 = 2390. */
export function xpForLevel(level) {
  let total = 0;
  for (let n = 0; n < level; n++) total += xpToNext(n);
  return total;
}

export function levelFromXp(xp) {
  let level = 0;
  while (level < LEVEL_CAP && xp >= xpForLevel(level + 1)) level++;
  return level;
}

export function stageForLevel(level) {
  if (level === 0) return "egg";
  if (level <= 4) return "baby";
  if (level <= 9) return "teen";
  return "adult";
}

/** Add XP (learning only — callers enforce the source). Returns level-up info. */
export function addXp(s, amount) {
  const beforeLevel = s.pet.level;
  const beforeStage = stageForLevel(beforeLevel);
  s.pet.xp += amount;
  s.pet.level = levelFromXp(s.pet.xp);
  const afterStage = stageForLevel(s.pet.level);
  return {
    leveled: s.pet.level > beforeLevel,
    evolved: afterStage !== beforeStage ? afterStage : null,
  };
}

/** Derived mood (drives the sprite): happy on study days, okay otherwise. */
export function mood(s, today) {
  return s.srs.lastSessionDate === today ? "happy" : "okay";
}
