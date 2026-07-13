// Daily deck builder + deterministic format helpers (systems.md §4).

import { hash, mulberry32, seededShuffle } from "../core/rng.js";
import { isDue } from "./srs.js";

export const DECK_SIZE = 10;
export const NEW_PER_DAY = 5;
export const PRACTICE_CARDS_PER_DAY = 10;

/**
 * Deck = due cards first (earliest due, then id, ≤10), then NEW cards in
 * content order (max 5/day). Empty → practice mode: seeded random 10 from seen.
 */
export function buildDeck(contentCards, srsCards, today, newToday) {
  const due = contentCards
    .filter((c) => isDue(srsCards[c.id], today))
    .sort((a, b) => {
      const d = srsCards[a.id].due.localeCompare(srsCards[b.id].due);
      return d !== 0 ? d : a.id.localeCompare(b.id);
    })
    .slice(0, DECK_SIZE)
    .map((c) => c.id);

  const newBudget = Math.min(DECK_SIZE - due.length, Math.max(0, NEW_PER_DAY - newToday));
  const fresh = newBudget > 0
    ? contentCards.filter((c) => !srsCards[c.id]).slice(0, newBudget).map((c) => c.id)
    : [];

  const cardIds = [...due, ...fresh];
  if (cardIds.length > 0) return { cardIds, practice: false };

  // Practice mode: random 10 from seen cards, reproducible per date
  const seen = contentCards.filter((c) => srsCards[c.id]).map((c) => c.id);
  const rand = mulberry32(hash(today));
  const shuffled = seen.slice();
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
  }
  return { cardIds: shuffled.slice(0, PRACTICE_CARDS_PER_DAY), practice: true };
}

/** 3 same-pos-preferred distractors, seeded by hash(cardId + date). Returns shuffled options incl. the answer. */
export function mcOptions(card, pool, date, field) {
  const seed = hash(card.id + date);
  const others = pool.filter((c) => c.id !== card.id && c[field] !== card[field]);
  const samePos = others.filter((c) => c.pos === card.pos);
  const rest = others.filter((c) => c.pos !== card.pos);
  const picked = [];
  for (const group of [samePos, rest]) {
    for (const c of seededShuffle(group, seed)) {
      if (picked.length >= 3) break;
      if (!picked.includes(c[field])) picked.push(c[field]);
    }
  }
  return seededShuffle([card[field], ...picked], seed ^ 0x9e3779b9);
}

export const TILE_DISTRACTORS = 4;

/** Letter tiles: the answer's letters + 4 seeded distractor letters, shuffled. */
export function tileLetters(card, date) {
  const seed = hash(card.id + date);
  const rand = mulberry32(seed);
  const letters = card.en.toLowerCase().replace(/[^a-z]/g, "").split("");
  const alphabet = "abcdefghijklmnopqrstuvwxyz";
  const extras = [];
  while (extras.length < TILE_DISTRACTORS) {
    extras.push(alphabet[Math.floor(rand() * 26)]);
  }
  return seededShuffle([...letters, ...extras], seed ^ 0x85ebca6b);
}

/** Tile-speller PASS rule: tapped sequence equals the answer, case-insensitive. */
export function tileMatch(tapped, answer) {
  return tapped.toLowerCase() === answer.toLowerCase().replace(/[^a-z]/gi, "");
}
