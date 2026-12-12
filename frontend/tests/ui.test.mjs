// Run: node frontend/tests/ui.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { STR, t } from "../js/i18n.js";
import { segments, meterRange, sortSignals, summaryText } from "../js/render.js";
import { createEngine } from "../js/engine.js";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const json = (p) => JSON.parse(readFileSync(path.join(root, p), "utf8"));
const rules = json("shared/rules.json");
const engine = createEngine(rules);

test("English and Hindi UI strings have identical keys and no empty values", () => {
  const en = Object.keys(STR.en).sort();
  const hi = Object.keys(STR.hi).sort();
  assert.deepEqual(hi, en);
  for (const l of ["en", "hi"]) for (const [k, v] of Object.entries(STR[l])) assert.ok(v.trim(), `${l}.${k} is empty`);
});

test("every action, uncertainty and level key the engine can emit has a UI string", () => {
  const needed = [];
  for (const a of ["never_share_secret", "upi_pin_only_to_pay", "no_digital_arrest", "no_install_apps", "dont_open_link", "call_relative", "verify_official", "dont_pay_now", "report_1930", "stay_alert"]) needed.push("act_" + a);
  for (const u of ["no_sender_check", "links_not_opened", "short_text", "mixed_language", "unknown_language", "low_not_safe", "mitigated"]) needed.push("unc_" + u);
  for (const l of ["high", "medium", "low"]) needed.push("level_" + l, "level_" + l + "_sub");
  for (const c of ["limited", "moderate", "higher"]) needed.push("confidence_" + c, "confidence_note_" + c);
  for (const k of needed) { assert.ok(STR.en[k], "en " + k); assert.ok(STR.hi[k], "hi " + k); }
});

test("engine actions and uncertainty keys are all translated (checked over all datasets)", () => {
  const texts = ["dev", "test", "test2"].flatMap((f) => json(`data/eval_${f}.json`).map((d) => d.text));
  for (const text of texts) {
    const r = engine.analyze(text);
    for (const a of r.actions) assert.ok(STR.hi["act_" + a] && STR.en["act_" + a], a);
    for (const u of r.uncertainty) assert.ok(STR.hi["unc_" + u] && STR.en["unc_" + u], u);
  }
});

test("every rule, mitigator, category and link flag has both English and Hindi text", () => {
  for (const s of rules.signals) for (const f of ["label", "why"]) { assert.ok(s[f].en && s[f].hi, s.id + "." + f); }
  for (const m of rules.mitigators) for (const f of ["label", "why"]) assert.ok(m[f].en && m[f].hi, m.id);
  for (const [k, c] of Object.entries(rules.categories)) assert.ok(c.en && c.hi, k);
  for (const [k, f] of Object.entries(rules.url.flags)) for (const g of ["label", "why"]) assert.ok(f[g].en && f[g].hi, k);
  const cats = new Set(rules.signals.map((s) => s.category));
  for (const c of cats) assert.ok(rules.categories[c], "category missing: " + c);
});

test("t() interpolates and falls back to English then key", () => {
  assert.equal(t("en", "char_count", { n: 5, max: 10 }), "5 of 10 characters");
  assert.equal(t("hi", "no_such_key"), "no_such_key");
});

test("segments() covers the whole text exactly and keeps order", () => {
  const text = "Hello 😀 share your OTP now";
  const r = engine.analyze(text);
  const segs = segments(text, r.highlights);
  assert.equal(segs.map((s) => s.text).join(""), text);
  assert.ok(segs.some((s) => s.category === "credential"));
});

test("segments() with overlapping highlights prefers the more severe category", () => {
  const segs = segments("abcdef", [
    { start: 0, end: 4, category: "urgency", signal: "u" },
    { start: 2, end: 6, category: "credential", signal: "c" },
  ]);
  assert.equal(segs.map((s) => s.text).join(""), "abcdef");
  assert.equal(segs.find((s) => s.text.includes("c")).category, "credential");
  assert.equal(segs[0].category, "urgency");
});

test("segments() tolerates out-of-range and empty highlights", () => {
  assert.deepEqual(segments("", []), []);
  const segs = segments("abc", [{ start: -5, end: 99, category: "link", signal: "x" }]);
  assert.equal(segs.length, 1);
  assert.equal(segs[0].text, "abc");
});

test("meterRange is clamped and wider when confidence is limited", () => {
  assert.deepEqual(meterRange(2, "limited"), { lo: 0, hi: 22, at: 2 });
  assert.equal(meterRange(99, "higher").hi, 100);
  const a = meterRange(50, "limited"), b = meterRange(50, "higher");
  assert.ok(a.hi - a.lo > b.hi - b.lo);
});

test("summary text never uses a 'safe' verdict and is bilingual", () => {
  const r = engine.analyze("Lunch at 1?");
  for (const lang of ["en", "hi"]) {
    const s = summaryText(r, lang);
    assert.ok(!/\bis safe\b|\bsafe to\b/i.test(s));
    assert.ok(s.includes(STR[lang].summary_footer));
  }
});

test("UI strings never claim a message is definitely safe", () => {
  for (const [k, v] of Object.entries(STR.en)) {
    if (!k.startsWith("level_") && !k.startsWith("unc_")) continue;
    assert.ok(!/definitely safe|100% safe|verified safe|is safe and/i.test(v), k);
  }
  assert.match(STR.en.level_low, /No strong warning signs found/);
  assert.match(STR.en.level_low_sub, /not a guarantee/);
});

test("samples cover high, medium-or-high and low outcomes, as expected", () => {
  const samples = json("frontend/data/samples.json");
  const lv = Object.fromEntries(samples.map((s) => [s.id, engine.analyze(s.text).risk.level]));
  for (const id of ["kyc", "refund", "hindi_otp", "arrest"]) assert.equal(lv[id], "high", id);
  assert.notEqual(lv.hinglish, "low");
  assert.notEqual(lv.courier, "low");
  assert.equal(lv.legit_otp, "low");
  assert.equal(lv.legit_urgent, "low");
  for (const s of samples) { assert.ok(s.label.en && s.label.hi); assert.ok(!/\b\d{12,}\b/.test(s.text)); }
});

test("simulations are well formed: bilingual, each step has exactly one safe or more safe choices, feedback present", () => {
  const sims = json("frontend/data/simulations.json");
  assert.ok(sims.length >= 3);
  for (const s of sims) {
    assert.ok(s.title.en && s.title.hi && s.blurb.en && s.blurb.hi);
    for (const step of s.steps) {
      assert.ok(step.message.en && step.message.hi);
      assert.ok(step.choices.length >= 2);
      assert.ok(step.choices.some((c) => c.safe) && step.choices.some((c) => !c.safe));
      for (const c of step.choices) assert.ok(c.text.en && c.text.hi && c.feedback.en && c.feedback.hi);
    }
  }
});

test("simulation messages are recognised by the engine as risky where they are scams", () => {
  const sims = json("frontend/data/simulations.json");
  const first = engine.analyze(sims[0].steps[0].message.en);
  assert.notEqual(first.risk.level, "low");
  const kyc = engine.analyze(sims[1].steps[0].message.en);
  assert.equal(kyc.risk.level, "high");
});

test("evaluation summary is consistent with its counts and flags non-independent sets", () => {
  const sum = json("frontend/data/eval_summary.json");
  assert.equal(sum.length, 4);
  for (const e of sum) {
    assert.equal(e.tp + e.fn + e.fp + e.tn, e.n);
    assert.ok(Math.abs(e.recall - e.tp / (e.tp + e.fn)) < 1e-9);
    assert.ok(e.name.en && e.name.hi);
  }
  assert.equal(sum.filter((e) => e.independent).length, 2);
  assert.equal(sum.find((e) => e.id === "dev").independent, false);
});

test("front-end source never uses innerHTML, eval or inline handlers (XSS hygiene)", () => {
  for (const f of ["frontend/js/app.js", "frontend/js/render.js", "frontend/js/engine.js", "frontend/index.html"]) {
    const src = readFileSync(path.join(root, f), "utf8");
    assert.ok(!/innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function/.test(src), f);
  }
  const html = readFileSync(path.join(root, "frontend/index.html"), "utf8");
  assert.ok(!/\son\w+=|<script(?![^>]*src=)/i.test(html));
  assert.ok(!/style="/.test(html));
});

test("front-end makes no calls to third-party origins", () => {
  for (const f of ["frontend/js/app.js", "frontend/index.html", "frontend/css/styles.css", "frontend/sw.js"]) {
    const src = readFileSync(path.join(root, f), "utf8");
    assert.ok(!/https?:\/\/(?!127\.0\.0\.1|localhost)[a-z0-9.-]+\.[a-z]{2,}/i.test(src.replace(/https?:\/\/www\.w3\.org\/\d+\/svg/g, "")), f);
  }
});
