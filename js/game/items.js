// Cosmetic item registry: milestone accessories (fixed rules, systems.md §6)
// and gacha capsule items (random, cosmetic-only — approved 2026-07-13).
// Slots: head, face, neck, body, held, background.
// Display names live in core/i18n.js under `item.<id>`.

export const ITEMS = {
  // milestone accessories
  nametag: { id: "nametag", slot: "neck", source: "milestone" },
  scarf: { id: "scarf", slot: "neck", source: "milestone" },
  hat: { id: "hat", slot: "head", source: "milestone" },
  glasses: { id: "glasses", slot: "face", source: "milestone" },
  crown: { id: "crown", slot: "head", source: "milestone" },
  backpack: { id: "backpack", slot: "body", source: "milestone" },
  goldmedal: { id: "goldmedal", slot: "neck", source: "milestone" },
  pencil: { id: "pencil", slot: "held", source: "milestone" },
  // gacha capsule items
  ribbon: { id: "ribbon", slot: "head", source: "gacha", rarity: "common" },
  bowtie: { id: "bowtie", slot: "neck", source: "gacha", rarity: "common" },
  flower: { id: "flower", slot: "head", source: "gacha", rarity: "common" },
  clover: { id: "clover", slot: "held", source: "gacha", rarity: "common" },
  strawhat: { id: "strawhat", slot: "head", source: "gacha", rarity: "rare" },
  sunglasses: { id: "sunglasses", slot: "face", source: "gacha", rarity: "rare" },
  balloon: { id: "balloon", slot: "held", source: "gacha", rarity: "rare" },
  "bg-beach": { id: "bg-beach", slot: "background", source: "gacha", rarity: "rare" },
  cape: { id: "cape", slot: "body", source: "gacha", rarity: "epic" },
  "bg-sakura": { id: "bg-sakura", slot: "background", source: "gacha", rarity: "epic" },
  "bg-space": { id: "bg-space", slot: "background", source: "gacha", rarity: "epic" },
};

export const GACHA_POOL = {
  common: ["ribbon", "bowtie", "flower", "clover"],
  rare: ["strawhat", "sunglasses", "balloon", "bg-beach"],
  epic: ["cape", "bg-sakura", "bg-space"],
};

// Odds are shown verbatim in the gacha screen (transparent-rules requirement).
export const GACHA_ODDS = { common: 0.6, rare: 0.3, epic: 0.1 };
