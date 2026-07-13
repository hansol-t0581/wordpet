// Minimal browser test harness (no toolchain on this machine — tests run in
// the browser; open tests.html).

export const results = [];
let currentSuite = "";

export function suite(name) {
  currentSuite = name;
}

export function test(name, fn) {
  try {
    fn();
    results.push({ suite: currentSuite, name, ok: true });
  } catch (e) {
    results.push({ suite: currentSuite, name, ok: false, err: String(e && e.message ? e.message : e) });
  }
}

export function expectEq(actual, expected, label = "") {
  const a = JSON.stringify(actual);
  const b = JSON.stringify(expected);
  if (a !== b) throw new Error(`${label} expected ${b}, got ${a}`);
}

export function expectClose(actual, expected, label = "", eps = 1e-9) {
  if (typeof actual !== "number" || Math.abs(actual - expected) > eps) {
    throw new Error(`${label} expected ≈${expected}, got ${actual}`);
  }
}

export function report(root) {
  const bySuite = new Map();
  for (const r of results) {
    if (!bySuite.has(r.suite)) bySuite.set(r.suite, []);
    bySuite.get(r.suite).push(r);
  }
  const failed = results.filter((r) => !r.ok);
  const h = document.createElement("div");
  h.innerHTML = `<h1>${failed.length === 0 ? "✅" : "❌"} ${results.length - failed.length}/${results.length} passed</h1>`;
  root.appendChild(h);
  for (const [name, rs] of bySuite) {
    const sec = document.createElement("section");
    sec.innerHTML = `<h2>${name}</h2>` + rs
      .map((r) => `<div class="${r.ok ? "ok" : "fail"}">${r.ok ? "✔" : "✘"} ${r.name}${r.ok ? "" : ` — <code>${r.err}</code>`}</div>`)
      .join("");
    root.appendChild(sec);
  }
  window.__TEST_RESULTS = { total: results.length, failed: failed.map((f) => `${f.suite} › ${f.name}: ${f.err}`) };
}
