// Tiny pub/sub bus. Emitters never know listeners (architecture.md §2).
// Events: state:changed, pet:fed, pet:woke, pet:leveled, pet:evolved,
//         review:completed, reward:unlocked, gacha:rolled

const handlers = new Map();

export function on(event, fn) {
  let set = handlers.get(event);
  if (!set) {
    set = new Set();
    handlers.set(event, set);
  }
  set.add(fn);
  return () => set.delete(fn);
}

export function emit(event, payload) {
  const set = handlers.get(event);
  if (set) for (const fn of [...set]) fn(payload);
}
