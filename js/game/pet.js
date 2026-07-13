// Pet math (systems.md §2–3). Numbers here are LAW.

const HOUR = 3600000;
export const DECAY_PER_MS = 100 / (48 * HOUR); // 100 → 0 in exactly 48 h
export const OFFLINE_CLAMP_MS = 14 * 24 * HOUR;
export const FOOD_MAX = 6;
export const FEED_AMOUNT = 25;
export const IDLE_FOOD_PERIOD_MS = 8 * HOUR;
export const IDLE_FOOD_BANK_CAP = 3;
export const DORMANCY_MS = 24 * HOUR;

/**
 * Apply elapsed time: fullness decay, dormancy check, idle food accrual.
 * Runs at boot and periodically while open. Mutates s. Returns food gained.
 */
export function offlineTick(s, nowMs) {
  const last = s.player.lastSeenAt;
  if (nowMs <= last) {
    s.player.lastSeenAt = nowMs; // clock went backwards — re-anchor, no accrual
    if (s.pet.lastIdleFoodAt > nowMs) s.pet.lastIdleFoodAt = nowMs;
    return 0;
  }
  const elapsed = Math.min(nowMs - last, OFFLINE_CLAMP_MS);

  // Fullness decay (continuous, incl. offline)
  if (s.pet.fullness > 0) {
    const timeToZero = s.pet.fullness / DECAY_PER_MS;
    if (elapsed >= timeToZero) {
      s.pet.fullness = 0;
      // real moment it hit zero (unclamped anchor — dormancy needs wall time)
      s.pet.fullnessZeroAt = last + timeToZero;
    } else {
      s.pet.fullness -= elapsed * DECAY_PER_MS;
    }
  }

  // Dormancy: fullness at 0 for 24 h continuous
  if (!s.pet.dormant && s.pet.fullnessZeroAt !== null && nowMs - s.pet.fullnessZeroAt >= DORMANCY_MS) {
    s.pet.dormant = true;
  }

  // Idle food: +1 per full 8 h, max +3 banked per return.
  // The anchor advances past ALL elapsed whole periods (the cap is per return,
  // not a queue), keeping the fractional remainder.
  if (s.pet.lastIdleFoodAt > nowMs) s.pet.lastIdleFoodAt = nowMs;
  const idleElapsed = Math.min(nowMs - s.pet.lastIdleFoodAt, OFFLINE_CLAMP_MS);
  const periods = Math.floor(idleElapsed / IDLE_FOOD_PERIOD_MS);
  let gained = 0;
  if (periods > 0) {
    const grant = Math.min(periods, IDLE_FOOD_BANK_CAP);
    const before = s.pet.food;
    s.pet.food = Math.min(FOOD_MAX, s.pet.food + grant);
    gained = s.pet.food - before;
    s.pet.lastIdleFoodAt = nowMs - (idleElapsed - periods * IDLE_FOOD_PERIOD_MS);
  }

  s.player.lastSeenAt = nowMs;
  return gained;
}

/** Feed one food item. Waking a dormant pet costs nothing extra. */
export function feed(s) {
  if (s.pet.food <= 0) return { fed: false, woke: false };
  s.pet.food -= 1;
  s.pet.fullness = Math.min(100, s.pet.fullness + FEED_AMOUNT);
  s.pet.fullnessZeroAt = null;
  const woke = s.pet.dormant;
  s.pet.dormant = false;
  return { fed: true, woke };
}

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

/** Derived mood (drives the sprite). */
export function mood(s, today) {
  if (s.pet.dormant) return "sleeping";
  if (s.pet.fullness === 0) return "wilted";
  if (s.pet.fullness < 25) return "sleepy";
  if (s.pet.fullness >= 60 && s.srs.lastSessionDate === today) return "happy";
  return "okay";
}
