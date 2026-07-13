// Single time source (systems.md §1). Injectable for tests.
let source = () => Date.now();

export function now() {
  return source();
}

export function setClockSource(fn) {
  source = fn;
}

export function resetClock() {
  source = () => Date.now();
}
