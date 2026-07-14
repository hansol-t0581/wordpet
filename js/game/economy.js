// Coin economy + gacha (approved 2026-07-13). Coins accrue passively AND from
// sessions; they buy cosmetic capsules only. XP remains learning-only — this
// module never touches XP or the SRS schedule.

import { GACHA_POOL, GACHA_ODDS } from "./items.js";

const HOUR = 3600000;
export const OFFLINE_CLAMP_MS = 14 * 24 * HOUR;
export const IDLE_COINS_PER_HOUR = 2;
export const IDLE_COINS_BANK_CAP = 100; // ≈ 2 days' worth per return
export const SESSION_COIN_BONUS = 10;
export const COINS_PER_CORRECT = 1;
export const GACHA_COST = 100;
export const DUPLICATE_REFUND = 30;

/** Idle coin accrual: +2 per full hour, capped per return. Anchor keeps the remainder. */
export function accrueIdleCoins(s, nowMs) {
  if (s.economy.lastCoinsAt > nowMs) {
    s.economy.lastCoinsAt = nowMs;
    return 0;
  }
  const elapsed = Math.min(nowMs - s.economy.lastCoinsAt, OFFLINE_CLAMP_MS);
  const hours = Math.floor(elapsed / HOUR);
  if (hours <= 0) return 0;
  const grant = Math.min(hours * IDLE_COINS_PER_HOUR, IDLE_COINS_BANK_CAP);
  s.economy.coins += grant;
  s.economy.lastCoinsAt = nowMs - (elapsed - hours * HOUR);
  return grant;
}

export function sessionCoins(correct) {
  return SESSION_COIN_BONUS + correct * COINS_PER_CORRECT;
}

/**
 * Roll one capsule. Randomness is cosmetic-only and the odds table is public.
 * `rand` injectable for tests; defaults to Math.random.
 */
export function rollGacha(s, rand = Math.random) {
  if (s.economy.coins < GACHA_COST) return null;
  s.economy.coins -= GACHA_COST;

  const r = rand();
  let rarity;
  if (r < GACHA_ODDS.epic) rarity = "epic";
  else if (r < GACHA_ODDS.epic + GACHA_ODDS.rare) rarity = "rare";
  else rarity = "common";

  const pool = GACHA_POOL[rarity];
  const itemId = pool[Math.floor(rand() * pool.length)];
  const duplicate = s.economy.owned.includes(itemId);
  if (duplicate) {
    s.economy.coins += DUPLICATE_REFUND;
  } else {
    s.economy.owned.push(itemId);
  }
  return { itemId, rarity, duplicate, refund: duplicate ? DUPLICATE_REFUND : 0 };
}
