// KST calendar-date helpers. All "days" in the game are KST dates (systems.md §1),
// regardless of device timezone.

const KST_OFFSET_MS = 9 * 3600000;
const DAY_MS = 86400000;

/** ms epoch → "YYYY-MM-DD" in KST. */
export function kstDate(ms) {
  const d = new Date(ms + KST_OFFSET_MS);
  const y = d.getUTCFullYear();
  const m = String(d.getUTCMonth() + 1).padStart(2, "0");
  const day = String(d.getUTCDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

/** "YYYY-MM-DD" → ms epoch of KST midnight. */
export function kstMidnightMs(date) {
  const [y, m, d] = date.split("-").map(Number);
  return Date.UTC(y, m - 1, d) - KST_OFFSET_MS;
}

export function addDays(date, n) {
  return kstDate(kstMidnightMs(date) + n * DAY_MS + 1000);
}

/** Whole days from a to b (b − a). */
export function diffDays(a, b) {
  return Math.round((kstMidnightMs(b) - kstMidnightMs(a)) / DAY_MS);
}

/** ISO week id (Mon–Sun) of a KST date, e.g. "2026-W28". */
export function isoWeekId(date) {
  const [y, m, d] = date.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  const dayNum = (dt.getUTCDay() + 6) % 7; // Mon=0 … Sun=6
  dt.setUTCDate(dt.getUTCDate() - dayNum + 3); // nearest Thursday
  const isoYear = dt.getUTCFullYear();
  const jan4 = new Date(Date.UTC(isoYear, 0, 4));
  const week = 1 + Math.round((dt.getTime() - jan4.getTime()) / DAY_MS / 7 + ((jan4.getUTCDay() + 6) % 7) / 7);
  return `${isoYear}-W${String(week).padStart(2, "0")}`;
}
