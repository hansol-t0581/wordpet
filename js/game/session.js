// Review-session orchestrator. Applies systems.md §3 XP rules and §4 in-session
// requeue; persists after every answer so closing mid-session loses nothing.

import { getState, update } from "../core/store.js";
import { emit } from "../core/events.js";
import { hash } from "../core/rng.js";
import { ALL_CARDS } from "./content.js";
import { buildDeck, PRACTICE_CARDS_PER_DAY } from "./deck.js";
import { answerCard } from "./srs.js";
import { addXp, FOOD_MAX } from "./pet.js";
import { markStudied, checkMilestones } from "./rewards.js";
import { sessionCoins } from "./economy.js";

export const XP_PASS_FIRST_TRY = 10;
export const XP_RETRY = 5;
export const XP_PRACTICE = 5;
export const SESSION_FOOD = 2;

export function startSession(today) {
  const s = getState();
  const deck = buildDeck(ALL_CARDS, s.srs.cards, today, s.srs.newToday);
  if (deck.cardIds.length === 0) return null;

  const newCards = new Set(deck.cardIds.filter((id) => !s.srs.cards[id]));
  if (!deck.practice && newCards.size > 0) {
    update((st) => {
      st.srs.newToday += newCards.size;
    });
  }
  return {
    queue: deck.cardIds.slice(),
    practice: deck.practice,
    total: deck.cardIds.length,
    resolved: 0,
    failedOnce: new Set(),
    newCards,
    correct: 0,
    firstTryPasses: 0,
    hadCloze: false,
    xpEarned: 0,
  };
}

/**
 * Format choice scaffolds recognition → production as a card matures:
 * NEW → mc-ek; young (reps ≤ 2) → multiple choice either direction;
 * mature (reps ≥ 3) → tile-speller / cloze. Seeded per card+date.
 */
export function pickFormat(card, entry, date) {
  const allowed = card.formats;
  const pick = (wanted) => {
    const ok = wanted.filter((f) => allowed.includes(f) && (f !== "cloze" || !!card.cloze));
    if (ok.length === 0) return allowed[0] || "mc-ek";
    return ok[hash(card.id + date + "fmt") % ok.length];
  };
  if (!entry) return pick(["mc-ek"]);
  if (entry.reps <= 2) return pick(["mc-ek", "mc-ke"]);
  return pick(["tile-speller", "cloze", "mc-ke"]);
}

/** Answer the card at the head of the queue. Mutates session + store. */
export function answer(session, pass, today, usedCloze) {
  const cardId = session.queue.shift();
  if (!cardId) throw new Error("session queue empty");
  if (usedCloze) session.hadCloze = true;

  let xp = 0;
  let leveled = false;
  let evolved = null;
  let unlocked = [];
  let resolved = true;

  update((s) => {
    if (session.practice) {
      if (pass) {
        session.correct += 1;
        s.rewards.totals.correctAllTime += 1;
        if (s.srs.practiceCardsToday < PRACTICE_CARDS_PER_DAY) {
          s.srs.practiceCardsToday += 1;
          xp = XP_PRACTICE;
        }
      }
      // practice never requeues and never touches SRS state (systems.md §4 rule 6)
    } else {
      const isRetry = session.failedOnce.has(cardId);
      const entry = s.srs.cards[cardId];
      if (!isRetry) {
        const next = answerCard(entry, pass, today);
        if (next) s.srs.cards[cardId] = next;
        if (pass) {
          xp = XP_PASS_FIRST_TRY;
          session.firstTryPasses += 1;
        } else {
          session.failedOnce.add(cardId);
          session.queue.push(cardId);
          resolved = false;
        }
      } else if (pass) {
        xp = XP_RETRY;
        // a NEW card that failed earlier gets its schedule entry on this first correct
        if (!s.srs.cards[cardId]) {
          s.srs.cards[cardId] = answerCard(undefined, true, today);
        }
      } else {
        // repeat FAIL on a requeued card: SRS already recorded the lapse; just requeue
        session.queue.push(cardId);
        resolved = false;
      }
      if (pass) {
        session.correct += 1;
        s.rewards.totals.correctAllTime += 1;
      }
    }

    if (resolved) session.resolved += 1;
    if (xp > 0) {
      session.xpEarned += xp;
      const r = addXp(s, xp);
      leveled = r.leveled;
      evolved = r.evolved;
    }
    unlocked = checkMilestones(s);
  });

  if (leveled) emit("pet:leveled", { level: getState().pet.level });
  if (evolved) emit("pet:evolved", { stage: evolved });
  for (const id of unlocked) emit("reward:unlocked", { id });

  return { pass, resolved, xp, leveled, evolved, unlocked };
}

export function isComplete(session) {
  return session.queue.length === 0;
}

/** All dealt cards answered → payout + streak (systems.md §2, §5). */
export function completeSession(session, today) {
  let summary = null;
  update((s) => {
    const firstStudyToday = s.rewards.streak.lastStudyDate !== today;
    s.pet.food = Math.min(FOOD_MAX, s.pet.food + SESSION_FOOD);
    const coins = sessionCoins(session.correct);
    s.economy.coins += coins;
    s.rewards.totals.sessionsAllTime += 1;
    s.srs.lastSessionDate = today;
    if (session.hadCloze) s.rewards.clozeSessionDone = true;
    markStudied(s, today);
    const unlocked = checkMilestones(s);
    summary = {
      xp: session.xpEarned,
      coins,
      food: SESSION_FOOD,
      streakNow: s.rewards.streak.current,
      practice: session.practice,
      unlocked,
      firstStudyToday,
    };
  });
  for (const id of summary.unlocked) emit("reward:unlocked", { id });
  emit("review:completed", {
    passes: session.correct,
    total: session.total,
    xp: summary.xp,
    coins: summary.coins,
  });
  return summary;
}
