// Domain tests. The 10 SRS vectors and the offline worked examples come from
// docs systems.md — they are LAW for this implementation.

import { suite, test, expectEq, expectClose } from "./harness.js";
import { answerCard } from "../js/game/srs.js";
import { defaultSave } from "../js/game/state.js";
import { offlineTick, feed, mood, levelFromXp, xpForLevel, stageForLevel, addXp } from "../js/game/pet.js";
import { reconcile, markStudied } from "../js/game/rewards.js";
import { buildDeck, mcOptions, tileLetters, tileMatch } from "../js/game/deck.js";
import { accrueIdleCoins, rollGacha, sessionCoins, GACHA_COST, DUPLICATE_REFUND, IDLE_COINS_BANK_CAP } from "../js/game/economy.js";
import { GACHA_POOL, ITEMS } from "../js/game/items.js";
import { addDays, diffDays, isoWeekId } from "../js/core/kst.js";

const H = 3600000;
const TODAY = "2026-07-13";
const T0 = Date.UTC(2026, 6, 10, 12, 0, 0);

// ---------- SRS: the 10 vectors ----------
suite("SRS-Lite: the 10 vectors (systems.md §4)");

function entry(reps, interval, ease, lapses) {
  return { reps, interval, ease, due: TODAY, lapses };
}

function checkAfter(label, result, reps, interval, ease, lapses, dueDays) {
  test(label, () => {
    if (!result) throw new Error("expected an entry, got null");
    expectEq(result.reps, reps, "reps");
    expectEq(result.interval, interval, "interval");
    expectClose(result.ease, ease, "ease");
    expectEq(result.lapses, lapses, "lapses");
    expectEq(result.due, addDays(TODAY, dueDays), "due");
  });
}

checkAfter("1. NEW + PASS → 1,1,2.50,0 due+1", answerCard(undefined, true, TODAY), 1, 1, 2.5, 0, 1);
checkAfter("2. (1,1,2.50,0)+PASS → 2,3 due+3", answerCard(entry(1, 1, 2.5, 0), true, TODAY), 2, 3, 2.5, 0, 3);
checkAfter("3. (2,3,2.50,0)+PASS → 3,8 (round-half-up)", answerCard(entry(2, 3, 2.5, 0), true, TODAY), 3, 8, 2.5, 0, 8);
checkAfter("4. (3,8,2.50,0)+PASS → 4,20", answerCard(entry(3, 8, 2.5, 0), true, TODAY), 4, 20, 2.5, 0, 20);
checkAfter("5. (2,3,1.30,2)+PASS → 3,4 (max guard)", answerCard(entry(2, 3, 1.3, 2), true, TODAY), 3, 4, 1.3, 2, 4);
checkAfter("6. (6,50,2.50,0)+FAIL → 1,1,2.30,1", answerCard(entry(6, 50, 2.5, 0), false, TODAY), 1, 1, 2.3, 1, 1);
checkAfter("7. (1,1,2.30,1)+PASS → 2,3,2.30,1", answerCard(entry(1, 1, 2.3, 1), true, TODAY), 2, 3, 2.3, 1, 3);
checkAfter("8. (2,5,2.30,1)+PASS → 3,12 (11.5 up)", answerCard(entry(2, 5, 2.3, 1), true, TODAY), 3, 12, 2.3, 1, 12);
checkAfter("9. (3,7,1.30,4)+FAIL → floor holds, lapses 5", answerCard(entry(3, 7, 1.3, 4), false, TODAY), 1, 1, 1.3, 5, 1);
checkAfter("10. (9,150,2.50,0)+PASS → 180 cap", answerCard(entry(9, 150, 2.5, 0), true, TODAY), 10, 180, 2.5, 0, 180);
test("NEW + FAIL creates no entry", () => expectEq(answerCard(undefined, false, TODAY), null));

// ---------- Pet: worked offline examples ----------
suite("Pet offline tick (systems.md §2 worked examples)");

function freshSave(food = 0) {
  const s = defaultSave(T0);
  s.pet.food = food;
  return s;
}

test("school day 21 h: fullness 56.25, +2 food, okay", () => {
  const s = freshSave();
  offlineTick(s, T0 + 21 * H);
  expectClose(s.pet.fullness, 56.25, "fullness", 1e-6);
  expectEq(s.pet.food, 2, "food");
  expectEq(s.pet.dormant, false, "dormant");
  expectEq(mood(s, "2026-07-11"), "okay", "mood");
});

test("weekend 70 h: wilted NOT dormant, food capped +3, zero at 48 h", () => {
  const s = freshSave();
  offlineTick(s, T0 + 70 * H);
  expectEq(s.pet.fullness, 0, "fullness");
  expectEq(s.pet.food, 3, "food");
  expectEq(s.pet.dormant, false, "dormant");
  expectEq(s.pet.fullnessZeroAt, T0 + 48 * H, "fullnessZeroAt");
  expectEq(mood(s, TODAY), "wilted", "mood");
});

test("vacation 14 d: dormant; one feed wakes with zero loss", () => {
  const s = freshSave();
  s.pet.xp = 500;
  s.pet.level = levelFromXp(500);
  const lvl = s.pet.level;
  offlineTick(s, T0 + 14 * 24 * H);
  expectEq(s.pet.dormant, true, "dormant");
  expectEq(s.pet.food, 3, "food");
  expectEq(mood(s, "2026-07-24"), "sleeping", "mood");
  const r = feed(s);
  expectEq(r.woke, true, "woke");
  expectEq(s.pet.dormant, false, "dormant after feed");
  expectEq(s.pet.fullness, 25, "fullness after feed");
  expectEq(s.pet.level, lvl, "level never reduced");
});

test("dormancy needs 24 h continuously at zero across ticks", () => {
  const s = freshSave();
  offlineTick(s, T0 + 48 * H);
  expectEq(s.pet.dormant, false, "at zero");
  offlineTick(s, T0 + 71 * H);
  expectEq(s.pet.dormant, false, "23 h at zero");
  offlineTick(s, T0 + 72 * H + 1);
  expectEq(s.pet.dormant, true, "24 h at zero");
});

test("idle food anchor keeps the fractional remainder", () => {
  const s = freshSave();
  offlineTick(s, T0 + 12 * H);
  expectEq(s.pet.food, 1, "after 12 h");
  offlineTick(s, T0 + 16 * H);
  expectEq(s.pet.food, 2, "after 16 h");
});

test("elapsed clamped to 14 days for resource math", () => {
  const s = freshSave();
  offlineTick(s, T0 + 60 * 24 * H);
  expectEq(s.pet.food, 3, "food");
  expectEq(s.pet.dormant, true, "dormant");
});

test("feeding clamps at 100 and clears the zero timer", () => {
  const s = freshSave(6);
  offlineTick(s, T0 + 49 * H);
  expectEq(s.pet.fullness, 0, "at zero");
  feed(s);
  expectEq(s.pet.fullness, 25, "after feed");
  expectEq(s.pet.fullnessZeroAt, null, "zero timer cleared");
  feed(s); feed(s); feed(s);
  expectEq(s.pet.fullness, 100, "full");
  feed(s);
  expectEq(s.pet.fullness, 100, "clamped");
  expectEq(s.pet.food, 1, "food spent");
});

suite("Growth (systems.md §3)");

test("cumulative XP to L10 is 2390", () => expectEq(xpForLevel(10), 2390));
test("hatch at 50 XP; stage boundaries", () => {
  expectEq(levelFromXp(49), 0);
  expectEq(levelFromXp(50), 1);
  expectEq(stageForLevel(0), "egg");
  expectEq(stageForLevel(4), "baby");
  expectEq(stageForLevel(5), "teen");
  expectEq(stageForLevel(9), "teen");
  expectEq(stageForLevel(10), "adult");
});
test("level capped at 10; XP keeps accruing", () => expectEq(levelFromXp(99999), 10));
test("addXp reports hatch as evolution", () => {
  const s = defaultSave(T0);
  s.pet.xp = 45;
  const r = addXp(s, 10);
  expectEq(r.leveled, true, "leveled");
  expectEq(r.evolved, "baby", "evolved");
});

// ---------- Streak ----------
suite("Streak, grace, exam mode (systems.md §5)");

function studied(lastStudyDate, current) {
  const s = defaultSave(T0);
  s.rewards.streak.lastStudyDate = lastStudyDate;
  s.rewards.streak.current = current;
  s.rewards.streak.best = current;
  s.rewards.streak.weekId = isoWeekId(lastStudyDate);
  return s;
}

test("no gap: intact, extends on study", () => {
  const s = studied("2026-07-12", 5);
  reconcile(s, "2026-07-13");
  expectEq(s.rewards.streak.current, 5);
  markStudied(s, "2026-07-13");
  expectEq(s.rewards.streak.current, 6);
});

test("normal weekend exactly consumes the week's 2 grace tokens", () => {
  const s = studied("2026-07-10", 7);
  reconcile(s, "2026-07-13");
  expectEq(s.rewards.streak.current, 7, "kept");
  markStudied(s, "2026-07-13");
  expectEq(s.rewards.streak.current, 8, "extended");
});

test("three missed days break the streak (best preserved)", () => {
  const s = studied("2026-07-08", 10);
  reconcile(s, "2026-07-12");
  expectEq(s.rewards.streak.current, 0, "reset");
  expectEq(s.rewards.streak.best, 10, "best");
});

test("exam mode days never consume grace nor break streak", () => {
  const s = studied("2026-07-06", 3);
  s.player.settings.examModeUntil = "2026-07-12";
  reconcile(s, "2026-07-13");
  expectEq(s.rewards.streak.current, 3, "kept");
  expectEq(s.rewards.streak.graceUsedThisWeek, 0, "grace untouched");
});

test("exam mode auto-clears past its date", () => {
  const s = studied("2026-07-12", 1);
  s.player.settings.examModeUntil = "2026-07-12";
  reconcile(s, "2026-07-13");
  expectEq(s.player.settings.examModeUntil, null);
});

test("daily counters reset on date change", () => {
  const s = studied("2026-07-12", 1);
  s.srs.newToday = 5;
  s.srs.practiceCardsToday = 10;
  s.srs.lastCounterDate = "2026-07-12";
  reconcile(s, "2026-07-13");
  expectEq(s.srs.newToday, 0);
  expectEq(s.srs.practiceCardsToday, 0);
});

// ---------- Deck ----------
suite("Deck builder + formats (systems.md §4)");

const cards = Array.from({ length: 20 }, (_, i) => ({
  id: `t-${String(i + 1).padStart(3, "0")}`,
  en: `word${i}`,
  kr: `단어${i}`,
  pos: i % 2 ? "n" : "v",
  formats: ["mc-ek"],
}));

test("due first (earliest due then id), then new, max 5 new", () => {
  const srs = {
    "t-003": { reps: 1, interval: 1, ease: 2.5, due: "2026-07-12", lapses: 0 },
    "t-001": { reps: 1, interval: 1, ease: 2.5, due: "2026-07-13", lapses: 0 },
    "t-002": { reps: 1, interval: 1, ease: 2.5, due: "2026-07-10", lapses: 0 },
    "t-004": { reps: 1, interval: 1, ease: 2.5, due: "2026-07-20", lapses: 0 },
  };
  const deck = buildDeck(cards, srs, "2026-07-13", 0);
  expectEq(deck.practice, false, "practice");
  expectEq(deck.cardIds.slice(0, 3), ["t-002", "t-003", "t-001"], "due order");
  expectEq(deck.cardIds.slice(3), ["t-005", "t-006", "t-007", "t-008", "t-009"], "new fill");
});

test("respects newToday budget", () => {
  const deck = buildDeck(cards, {}, "2026-07-13", 3);
  expectEq(deck.cardIds.length, 2);
});

test("practice deck: deterministic per date, 10 from seen", () => {
  const srs = {};
  for (let i = 1; i <= 12; i++) {
    srs[`t-${String(i).padStart(3, "0")}`] = { reps: 2, interval: 30, ease: 2.5, due: "2026-08-30", lapses: 0 };
  }
  const seenOnly = cards.filter((c) => srs[c.id]);
  const a = buildDeck(seenOnly, srs, "2026-07-13", 5);
  const b = buildDeck(seenOnly, srs, "2026-07-13", 5);
  expectEq(a.practice, true, "practice");
  expectEq(a.cardIds.length, 10, "size");
  expectEq(a.cardIds, b.cardIds, "seeded");
});

test("mc options: 4 unique, contains answer, deterministic", () => {
  const card = cards[0];
  const a = mcOptions(card, cards, "2026-07-13", "kr");
  const b = mcOptions(card, cards, "2026-07-13", "kr");
  expectEq(a.length, 4, "count");
  expectEq(new Set(a).size, 4, "unique");
  expectEq(a.includes(card.kr), true, "answer present");
  expectEq(a, b, "deterministic");
});

test("tile letters: contains answer letters + 4 extras, deterministic; match rule", () => {
  const card = { id: "x-1", en: "Borrow", kr: "빌리다", pos: "v", formats: ["tile-speller"] };
  const a = tileLetters(card, "2026-07-13");
  const b = tileLetters(card, "2026-07-13");
  expectEq(a.length, 10, "6 letters + 4 extras");
  expectEq(a, b, "deterministic");
  expectEq(tileMatch("borrow", "Borrow"), true, "case-insensitive");
  expectEq(tileMatch("borow", "Borrow"), false, "wrong");
});

// ---------- Economy ----------
suite("Coin economy + gacha");

test("idle coins: +2 per full hour, remainder preserved", () => {
  const s = defaultSave(T0);
  s.economy.coins = 0;
  expectEq(accrueIdleCoins(s, T0 + 90 * 60000), 2, "1.5 h");
  expectEq(accrueIdleCoins(s, T0 + 2 * H), 2, "remainder + 30 min");
  expectEq(s.economy.coins, 4, "total");
});

test("idle coins cap per return", () => {
  const s = defaultSave(T0);
  s.economy.coins = 0;
  expectEq(accrueIdleCoins(s, T0 + 240 * H), IDLE_COINS_BANK_CAP);
});

test("session payout: bonus + per-correct", () => {
  expectEq(sessionCoins(10), 20);
  expectEq(sessionCoins(0), 10);
});

test("gacha: cost, odds bands, duplicate refund, can't overdraw", () => {
  const s = defaultSave(T0);
  s.economy.coins = 2 * GACHA_COST;
  const r1 = rollGacha(s, () => 0.05);
  expectEq(r1.rarity, "epic", "rarity");
  expectEq(r1.itemId, GACHA_POOL.epic[0], "item");
  expectEq(r1.duplicate, false, "fresh");
  expectEq(s.economy.coins, GACHA_COST, "paid");
  const r2 = rollGacha(s, () => 0.05);
  expectEq(r2.duplicate, true, "dup");
  expectEq(s.economy.coins, DUPLICATE_REFUND, "refund");
  expectEq(rollGacha(s, () => 0.05), null, "insufficient");
});

test("every gacha pool id exists in the registry", () => {
  for (const ids of Object.values(GACHA_POOL)) {
    for (const id of ids) expectEq(!!ITEMS[id], true, id);
  }
});

// ---------- KST ----------
suite("KST date helpers");

test("date math", () => {
  expectEq(addDays("2026-07-31", 1), "2026-08-01");
  expectEq(diffDays("2026-07-10", "2026-07-13"), 3);
});

test("ISO week ids (Mon–Sun)", () => {
  expectEq(isoWeekId("2026-07-13"), "2026-W29", "Monday");
  expectEq(isoWeekId("2026-07-12"), "2026-W28", "Sunday before");
  expectEq(isoWeekId("2026-01-01"), "2026-W01", "New Year");
});
