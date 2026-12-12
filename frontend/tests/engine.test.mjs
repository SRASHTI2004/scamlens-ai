// Run: node --test frontend/tests
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { createEngine, InputError, MAX_CHARS } from "../js/engine.js";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const rules = JSON.parse(readFileSync(path.join(root, "shared/rules.json"), "utf8"));
const engine = createEngine(rules);
const load = (f) => JSON.parse(readFileSync(path.join(root, "data", f), "utf8"));

test("rejects empty and non-string input", () => {
  assert.throws(() => engine.analyze(""), InputError);
  assert.throws(() => engine.analyze("   \n\t "), InputError);
  assert.throws(() => engine.analyze(null), InputError);
  assert.throws(() => engine.analyze(42), InputError);
});

test("rejects over-long input", () => {
  assert.throws(() => engine.analyze("a".repeat(MAX_CHARS + 1)), InputError);
  assert.doesNotThrow(() => engine.analyze("a".repeat(MAX_CHARS)));
});

test("never returns a safe verdict", () => {
  const r = engine.analyze("Lunch at 1? See you there.");
  assert.equal(r.risk.level, "low");
  assert.ok(r.uncertainty.includes("low_not_safe"));
  assert.ok(!("safe" in r.risk));
});

test("flags a UPI receive-money trap as high risk", () => {
  const r = engine.analyze("Refund pending. To receive money enter your UPI PIN in the collect request.");
  assert.equal(r.risk.level, "high");
  assert.ok(r.signals.some((s) => s.id === "collect_trap"));
  assert.ok(r.actions.includes("upi_pin_only_to_pay"));
});

test("does not flag 'never share your OTP' advice as a credential request", () => {
  const r = engine.analyze("Never share your OTP with anyone. Your bank will never ask for it.");
  assert.ok(!r.signals.some((s) => s.id === "credential_request"));
});

test("highlight offsets are code points and slice back to the matched text", () => {
  const text = "😀 Please share your OTP now";
  const r = engine.analyze(text);
  const h = r.highlights.find((x) => x.signal === "credential_request");
  assert.ok(h);
  const cps = Array.from(text);
  assert.equal(cps.slice(h.start, h.end).join("").toLowerCase(), "share your otp");
});

test("JS engine matches the Python engine on all labeled datasets and edge cases", () => {
  const fixture = JSON.parse(readFileSync(path.join(root, "frontend/tests/py_fixture.json"), "utf8"));
  assert.ok(fixture.length > 100);
  const diffs = [];
  for (const { text, result } of fixture) {
    const j = engine.analyze(text);
    const mine = {
      level: j.risk.level, score: j.risk.score, language: j.language, confidence: j.confidence,
      signals: j.signals.map((s) => s.id), highlights: j.highlights,
      urls: j.urls.map((u) => ({ host: u.host, flags: u.flags, start: u.start, end: u.end })),
      mitigators: j.mitigators.map((m) => m.id), actions: j.actions, uncertainty: j.uncertainty,
    };
    try { assert.deepEqual(mine, result); } catch { diffs.push(text.slice(0, 70)); }
  }
  assert.deepEqual(diffs, [], "engines disagree on: " + diffs.join(" | "));
});