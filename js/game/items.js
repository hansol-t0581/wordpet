// Cosmetic item registry: milestone accessories (fixed rules, systems.md §6)
// and gacha capsule items (random, cosmetic-only — approved 2026-07-13).
// Slots: head, face, neck, body, held, background.

export const ITEMS = {
  // milestone accessories
  nametag: { id: "nametag", name: "이름표", slot: "neck", source: "milestone" },
  scarf: { id: "scarf", name: "목도리", slot: "neck", source: "milestone" },
  hat: { id: "hat", name: "모자", slot: "head", source: "milestone" },
  glasses: { id: "glasses", name: "안경", slot: "face", source: "milestone" },
  crown: { id: "crown", name: "왕관", slot: "head", source: "milestone" },
  backpack: { id: "backpack", name: "가방", slot: "body", source: "milestone" },
  goldmedal: { id: "goldmedal", name: "금메달", slot: "neck", source: "milestone" },
  pencil: { id: "pencil", name: "연필", slot: "held", source: "milestone" },
  // gacha capsule items
  ribbon: { id: "ribbon", name: "리본", slot: "head", source: "gacha", rarity: "common" },
  bowtie: { id: "bowtie", name: "나비넥타이", slot: "neck", source: "gacha", rarity: "common" },
  flower: { id: "flower", name: "꽃", slot: "head", source: "gacha", rarity: "common" },
  clover: { id: "clover", name: "네잎클로버", slot: "held", source: "gacha", rarity: "common" },
  strawhat: { id: "strawhat", name: "밀짚모자", slot: "head", source: "gacha", rarity: "rare" },
  sunglasses: { id: "sunglasses", name: "선글라스", slot: "face", source: "gacha", rarity: "rare" },
  balloon: { id: "balloon", name: "풍선", slot: "held", source: "gacha", rarity: "rare" },
  "bg-beach": { id: "bg-beach", name: "바닷가 배경", slot: "background", source: "gacha", rarity: "rare" },
  cape: { id: "cape", name: "망토", slot: "body", source: "gacha", rarity: "epic" },
  "bg-sakura": { id: "bg-sakura", name: "벚꽃 배경", slot: "background", source: "gacha", rarity: "epic" },
  "bg-space": { id: "bg-space", name: "우주 배경", slot: "background", source: "gacha", rarity: "epic" },
};

export const GACHA_POOL = {
  common: ["ribbon", "bowtie", "flower", "clover"],
  rare: ["strawhat", "sunglasses", "balloon", "bg-beach"],
  epic: ["cape", "bg-sakura", "bg-space"],
};

// Odds are shown verbatim in the gacha screen (transparent-rules requirement).
export const GACHA_ODDS = { common: 0.6, rare: 0.3, epic: 0.1 };

export const RARITY_LABEL = { common: "일반", rare: "레어", epic: "에픽" };
