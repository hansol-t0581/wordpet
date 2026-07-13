// Content loader. To add your own vocabulary: copy a unit file in js/content/,
// edit the cards, then add one import + one line to UNIT_FILES below.
// Card ids must stay stable forever (architecture.md §3.2).

import u1 from "../content/m1-u1.js";
import u2 from "../content/m1-u2.js";

const UNIT_FILES = [u1, u2];

function loadAll() {
  const cards = [];
  const seen = new Set();
  for (const file of UNIT_FILES) {
    for (const card of file.cards) {
      if (!card.id || !card.en || !card.kr || seen.has(card.id)) continue;
      seen.add(card.id);
      cards.push(card);
    }
  }
  return cards;
}

/** All cards in content order (deck builder depends on this order). */
export const ALL_CARDS = loadAll();

const byId = new Map(ALL_CARDS.map((c) => [c.id, c]));

export function getCard(id) {
  return byId.get(id);
}
