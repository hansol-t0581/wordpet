// Save schema follows architecture.md §3.1, extended with the coin economy
// slice (approved 2026-07-13: passive coins + gacha cosmetics; XP stays
// learning-only). v2 (2026-07-14): feeding removed, UI language added.
// v3 (2026-07-15): exam mode removed; UI language defaults to English.

export function defaultSave(nowMs) {
  return {
    schemaVersion: 3,
    player: {
      createdAt: nowMs,
      lastSeenAt: nowMs,
      named: false,
      settings: { sound: true, lang: "en" },
    },
    pet: {
      name: "콩이",
      speciesId: "v1-default",
      branchId: null,
      xp: 0,
      level: 0,
      equipped: [],
    },
    srs: {
      cards: {},
      newToday: 0,
      practiceCardsToday: 0,
      lastSessionDate: null,
      lastCounterDate: null,
    },
    rewards: {
      streak: { current: 0, best: 0, lastStudyDate: null, graceUsedThisWeek: 0, weekId: "" },
      unlocked: [],
      clozeSessionDone: false,
      totals: { correctAllTime: 0, sessionsAllTime: 0 },
    },
    economy: { coins: 30, lastCoinsAt: nowMs, owned: [], background: null },
    featureSlices: {},
  };
}
