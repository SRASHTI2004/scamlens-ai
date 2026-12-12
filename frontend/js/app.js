import { t } from "./i18n.js";
import { segments, meterRange, sortSignals, summaryText, brandNames } from "./render.js";
import { createEngine, InputError, MAX_CHARS } from "./engine.js";

const $ = (s, r = document) => r.querySelector(s);
const SVG_NS = "http://www.w3.org/2000/svg";
const browserOnly = document.documentElement.dataset.mode === "browser";
const appUrl = (path) => new URL("../" + path, import.meta.url);

const state = {
  lang: "en",
  tab: "check",
  rules: null,
  engine: null,
  last: null, // { result, text }
  check: null,
  offline: false,
  samples: [],
  sims: [],
  evalSummary: [],
  sim: null, // { index, step, score, answered }
};

/* ---------- tiny DOM helpers (text is always set via textContent or text nodes) ---------- */
function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v == null) continue;
    if (k === "class") n.className = v;
    else if (k === "text") n.textContent = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) n.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  return n;
}
const ICONS = {
  high: "M12 2.5l7.5 3v6c0 5-3.2 8.6-7.5 10-4.3-1.4-7.5-5-7.5-10v-6z M12 7.5v5.5 M12 16.2v.1",
  medium: "M12 3l10 17.5H2z M12 9.5v5 M12 17.4v.1",
  low: "M10.5 3.5a7 7 0 1 0 0 14 7 7 0 0 0 0-14z M20.5 20.5l-5-5 M8.8 8.9a1.9 1.9 0 1 1 2.8 1.7c-.7.4-1.1.8-1.1 1.6 M10.5 14.2v.1",
  chev: "M9 5l7 7-7 7",
};
function icon(name, cls = "ico") {
  const s = document.createElementNS(SVG_NS, "svg");
  s.setAttribute("viewBox", "0 0 24 24");
  s.setAttribute("class", cls);
  s.setAttribute("aria-hidden", "true");
  s.setAttribute("focusable", "false");
  const p = document.createElementNS(SVG_NS, "path");
  p.setAttribute("d", ICONS[name]);
  p.setAttribute("fill", "none");
  p.setAttribute("stroke", "currentColor");
  p.setAttribute("stroke-width", "1.9");
  p.setAttribute("stroke-linecap", "round");
  p.setAttribute("stroke-linejoin", "round");
  s.append(p);
  return s;
}
const L = (obj) => (obj && (obj[state.lang] ?? obj.en)) ?? "";
const tr = (k, v) => t(state.lang, k, v);
const catName = (c) => L(state.rules?.categories?.[c]) || c;

/* ---------- engine loading and analysis with offline fallback ---------- */
async function loadRules() {
  if (state.rules) return state.rules;
  const r = await fetch(appUrl("shared/rules.json"), { cache: "no-cache" });
  if (!r.ok) throw new Error("rules unavailable");
  state.rules = await r.json();
  state.engine = createEngine(state.rules);
  return state.rules;
}

async function analyzeViaServer(text, cancellation) {
  const r = await fetch(appUrl("api/analyze"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
    signal: AbortSignal.any([cancellation, AbortSignal.timeout(5000)]),
  });
  if (r.status === 422) throw new InputError("invalid");
  if (!r.ok) throw new Error("server " + r.status);
  return await r.json();
}

async function analyze(text, cancellation) {
  if (!browserOnly) {
    try {
      return await analyzeViaServer(text, cancellation);
    } catch (e) {
      if (cancellation.aborted || e instanceof InputError) throw e;
    }
  }
  await loadRules();
  return state.engine.analyze(text);
}

/* ---------- i18n ---------- */
function applyI18n() {
  document.documentElement.lang = state.lang === "hi" ? "hi" : "en";
  for (const n of document.querySelectorAll("[data-i18n]")) n.textContent = tr(n.dataset.i18n);
  $("#msg").setAttribute("placeholder", tr("input_placeholder"));
  const b = $("#langBtn");
  b.textContent = state.lang === "hi" ? "EN" : "हिं";
  b.setAttribute("aria-label", tr("lang_toggle"));
  updateCounter();
  renderSamples();
  if (state.check) { $("#checkBtn").textContent = tr("btn_checking"); renderLoading(); }
  else if (state.last) renderResult(state.last.result, state.last.text, false);
  else renderEmpty();
  renderPractice();
  renderAbout();
  if (state.offline) setBanner(true);
}

function setLang(l) {
  state.lang = l;
  try { localStorage.setItem("scamlens.lang", l); } catch { /* storage unavailable */ }
  applyI18n();
}

/* ---------- tabs ---------- */
function showTab(name, focus = false) {
  if (!["check", "practice", "about"].includes(name)) name = "check";
  state.tab = name;
  for (const b of document.querySelectorAll(".tabs [role=tab]")) {
    const on = b.dataset.tab === name;
    b.setAttribute("aria-selected", on ? "true" : "false");
    b.tabIndex = on ? 0 : -1;
    if (on && focus) b.focus();
  }
  for (const n of ["check", "practice", "about"]) $("#panel-" + n).hidden = n !== name;
  if (history.replaceState) history.replaceState(null, "", "#" + name);
}

/* ---------- input + states ---------- */
function updateCounter() {
  const n = Array.from($("#msg").value).length;
  $("#counter").textContent = tr("char_count", { n, max: MAX_CHARS });
}
function fieldError(msg) {
  const e = $("#msgErr");
  e.hidden = !msg;
  e.textContent = msg || "";
  $("#msg").setAttribute("aria-invalid", msg ? "true" : "false");
}
function setBanner(on) {
  state.offline = on;
  const b = $("#banner");
  b.hidden = !on;
  b.replaceChildren();
  if (!on) return;
  b.append(
    el("div", {}, el("strong", { text: tr("banner_offline_title") }), el("p", { text: tr("banner_offline_body") })),
    el("button", { class: "btn ghost small", type: "button", text: tr("btn_retry_server"), onclick: retryServer }),
  );
}
async function retryServer() {
  try {
    const r = await fetch(appUrl("api/health"), { cache: "no-store", signal: AbortSignal.timeout(5000) });
    if (r.ok) { setBanner(false); return; }
  } catch { /* still offline */ }
  setBanner(true);
}

function renderEmpty() {
  delete $("#results").dataset.level;
  const lens = document.createElementNS(SVG_NS, "svg");
  lens.setAttribute("viewBox", "0 0 24 24"); lens.setAttribute("class", "lens"); lens.setAttribute("aria-hidden", "true");
  lens.append(icon("low").firstChild);
  $("#results").replaceChildren(
    el("div", { class: "card empty" }, lens,
      el("h2", { text: tr("empty_title") }),
      el("ol", {}, el("li", { text: tr("empty_step1") }), el("li", { text: tr("empty_step2") }), el("li", { text: tr("empty_step3") }))),
  );
}
function renderLoading() {
  delete $("#results").dataset.level;
  $("#results").replaceChildren(
    el("div", { class: "card", role: "status" },
      el("p", { class: "help", text: tr("loading") }),
      el("div", { class: "skeleton", "aria-hidden": "true" }, el("div", { class: "sk big" }), el("div", { class: "sk" }), el("div", { class: "sk" }), el("div", { class: "sk" }))),
  );
}

async function runCheck(text) {
  fieldError("");
  if (!text.trim()) { fieldError(tr("err_empty")); $("#msg").focus(); return; }
  if (Array.from(text).length > MAX_CHARS) { fieldError(tr("err_too_long", { max: MAX_CHARS })); $("#msg").focus(); return; }
  state.check?.abort();
  const check = new AbortController();
  state.check = check;
  const btn = $("#checkBtn");
  btn.disabled = true;
  btn.textContent = tr("btn_checking");
  $("#results").setAttribute("aria-busy", "true");
  const slow = setTimeout(renderLoading, 120);
  try {
    const result = await analyze(text, check.signal);
    if (check.signal.aborted) return;
    setBanner(!browserOnly && result.engine.location !== "server");
    state.last = { result, text };
    renderResult(result, text, state.tab === "check");
  } catch (e) {
    if (check.signal.aborted) return;
    state.last = null;
    fieldError(tr("err_generic"));
    renderEmpty();
  } finally {
    clearTimeout(slow);
    if (state.check === check) finishCheck();
  }
}

function finishCheck() {
  state.check = null;
  $("#checkBtn").disabled = false;
  $("#checkBtn").textContent = tr("btn_check");
  $("#results").setAttribute("aria-busy", "false");
}

function resetCheck() {
  state.check?.abort();
  if (state.check) finishCheck();
  state.last = null;
  fieldError("");
  renderEmpty();
}

function renderSamples() {
  const box = $("#samples");
  box.replaceChildren(...state.samples.map((s) => el("button", {
    class: "chip", type: "button", text: L(s.label),
    onclick: () => { $("#msg").value = s.text; updateCounter(); resetCheck(); runCheck(s.text); },
  })));
}

/* ---------- result ---------- */
function section(titleKey, body, extraClass = "") {
  return el("section", { class: "card " + extraClass }, el("h3", { class: "section-title", text: tr(titleKey) }), body);
}

function quoteFor(text, spans) {
  const cps = Array.from(text);
  return spans.slice(0, 3).map((sp) => {
    let q = cps.slice(sp.start, sp.end).join("").trim();
    if (q.length > 80) q = q.slice(0, 77) + "...";
    return q;
  });
}

function renderResult(res, text, moveFocus) {
  const lvl = res.risk.level;
  const lang = state.lang;
  const verdict = el("div", { class: "verdict " + lvl, tabindex: "-1", id: "verdict" },
    icon(lvl),
    el("div", {},
      el("h2", { text: tr("level_" + lvl) }),
      el("p", { text: tr("level_" + lvl + "_sub") })));

  const range = meterRange(res.risk.score, res.confidence);
  const meter = el("div", { class: "meter-wrap" },
    el("div", { class: "meter-head" }, el("span", { text: tr("meter_label") }), el("span", { text: tr("heuristic_note") })),
    el("div", { class: "meter", role: "img", "aria-label": `${tr("meter_label")}: ${tr("level_" + lvl)}. ${tr("confidence_label")}: ${tr("confidence_" + res.confidence)}.` },
      el("div", { class: "meter-range" }), el("div", { class: "meter-dot" })),
    el("div", { class: "meter-scale" }, el("span", { text: tr("meter_low") }), el("span", { text: tr("meter_high") })),
  );
  const mr = $(".meter-range", meter), md = $(".meter-dot", meter);
  mr.style.left = range.lo + "%"; mr.style.width = (range.hi - range.lo) + "%"; md.style.left = range.at + "%";

  const meta = el("div", { class: "meta" },
    el("span", { class: "pill", text: `${tr("confidence_label")}: ${tr("confidence_" + res.confidence)}` }),
    el("span", { class: "pill", text: res.engine.location === "server" ? tr("engine_server") : tr("engine_browser") }),
    el("span", { class: "pill", text: tr("engine_kind") }));
  const confNote = el("p", { class: "note", text: tr("confidence_note_" + res.confidence) });
  const top = el("div", { class: "card" }, verdict, meter, meta, confNote);
  if (res.privacy.sensitive_number) top.append(el("p", { class: "sensitive", role: "alert", text: tr("sensitive_notice") }));

  // do this now
  const acts = res.actions.map((a) => el("li", { text: tr("act_" + a) }));
  const now = section("section_now", el("ol", {}, acts), lvl === "low" ? "now" : "now priority");

  // annotated message
  const msg = el("div", { class: "msgbox", lang: res.language === "hi" ? "hi" : undefined });
  for (const seg of segments(text, res.highlights)) {
    if (!seg.category) { msg.append(seg.text); continue; }
    msg.append(el("mark", {
      class: "hl", "data-cat": seg.category, "data-signal": seg.signal, role: "button", tabindex: "0",
      title: catName(seg.category), text: seg.text,
    }));
  }
  const usedCats = [...new Set(res.highlights.map((h) => h.category))];
  const legend = el("div", { class: "legend", "aria-label": tr("legend") },
    ...usedCats.map((c) => el("span", { class: "key", "data-cat": c, text: catName(c) })));
  const msgCard = section("section_message", el("div", {}, msg, usedCats.length ? legend : null));

  // why list
  const sigs = sortSignals(res.signals);
  let whyCard = null;
  if (sigs.length) {
    const ul = el("ul", { class: "signals" });
    sigs.forEach((s, i) => {
      const bodyId = `sig-${s.id}`;
      const quotes = quoteFor(text, s.spans);
      const body = el("div", { class: "sig-body", id: bodyId, hidden: true },
        el("p", { text: L(s.why) }),
        quotes.length ? el("p", { class: "evidence" }, el("span", { text: tr("evidence_found") + ": " }), ...quotes.flatMap((q, j) => [j ? ", " : "", el("q", { text: q })])) : null,
        el("p", { class: "note", text: `${catName(s.category)} | ${tr("weight_label")}: ${Math.round(s.weight * 100) / 100}` }));
      const head = el("button", { class: "sig-head", type: "button", "aria-expanded": "false", "aria-controls": bodyId,
        onclick: () => toggleSignal(head, body) },
        el("span", { class: "key", "data-cat": s.category, text: catName(s.category) }),
        el("span", { class: "sig-title", text: L(s.label) }),
        el("span", { class: "strength " + (s.hard ? "hard" : "soft"), text: s.hard ? tr("strength_hard") : tr("strength_soft") }),
        icon("chev", "chev"));
      const li = el("li", { class: "signal", "data-signal": s.id }, head, body);
      ul.append(li);
      if (i === 0) { head.setAttribute("aria-expanded", "true"); body.hidden = false; }
    });
    whyCard = section("section_why", ul);
  }
  const mitCard = res.mitigators.length
    ? section("section_good", el("ul", {}, res.mitigators.map((m) => el("li", {}, el("strong", { text: L(m.label) + ". " }), L(m.why)))))
    : null;

  // links
  let linkCard = null;
  if (res.urls.length) {
    const rows = res.urls.map((u) => el("div", { class: "linkrow" },
      el("code", { text: u.raw }),
      u.flags.length
        ? el("ul", {}, u.flags.map((f) => { const d = state.rules?.url?.flags?.[f]; return el("li", {}, el("strong", { text: d ? L(d.label) : f }), d ? " - " + L(d.why) : ""); }))
        : el("p", { class: "note", text: tr("link_no_flags") }),
      u.official_for.length ? el("p", { class: "note", text: tr("link_official_for", { brands: brandNames(u.official_for) }) }) : null));
    linkCard = section("section_links", el("div", {}, rows, el("p", { class: "note", text: tr("link_not_opened") })));
  }

  const unk = section("section_unknown", el("ul", { class: "unknown" }, res.uncertainty.map((u) => el("li", { text: tr("unc_" + u) }))));
  const report = section("section_report", el("ul", {},
    ["report_1930", "report_portal", "report_chakshu", "report_bank"].map((k) => el("li", { text: tr(k) }))), "report");

  const copyBtn = el("button", { class: "btn ghost small", type: "button", text: tr("btn_copy") });
  copyBtn.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(summaryText(res, lang)); copyBtn.textContent = tr("copied"); }
    catch { copyBtn.textContent = tr("err_generic"); }
    setTimeout(() => { copyBtn.textContent = tr("btn_copy"); }, 1800);
  });
  const foot = el("div", { class: "res-footer" }, copyBtn);

  $("#results").replaceChildren(top, now, msgCard, ...[whyCard, mitCard, linkCard, unk, report].filter(Boolean), foot);
  $("#results").dataset.level = lvl;

  for (const m of $("#results").querySelectorAll("mark.hl")) {
    const go = () => focusSignal(m.dataset.signal);
    m.addEventListener("click", go);
    m.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
  }
  if (moveFocus) { $("#verdict").focus({ preventScroll: false }); $("#verdict").scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); }
}

function toggleSignal(head, body) {
  const open = head.getAttribute("aria-expanded") === "true";
  head.setAttribute("aria-expanded", open ? "false" : "true");
  body.hidden = open;
}
function focusSignal(id) {
  const li = $(`.signal[data-signal="${CSS.escape(id)}"]`);
  if (!li) return;
  const head = $(".sig-head", li), body = $(".sig-body", li);
  head.setAttribute("aria-expanded", "true");
  body.hidden = false;
  li.scrollIntoView({ block: "center", behavior: "auto" });
  head.focus();
}

/* ---------- practice ---------- */
function renderPractice() {
  const root = $("#practice");
  if (!state.sims.length) {
    root.replaceChildren(el("h2", { class: "page-title", text: tr("practice_title") }), el("p", { role: "status", text: tr("practice_unavailable") }));
    return;
  }
  if (state.sim == null) {
    root.replaceChildren(
      el("h2", { class: "page-title", text: tr("practice_title") }),
      el("p", { class: "lede", text: tr("practice_sub") }),
      el("div", { class: "sim-list" }, state.sims.map((s, i) => el("div", { class: "card sim-card" },
        el("h3", { text: L(s.title) }), el("p", { text: L(s.blurb) }),
        el("div", { class: "meta" }, el("span", { class: "pill", text: tr("practice_steps", { n: s.steps.length }) })),
        el("button", { class: "btn primary", type: "button", text: tr("practice_start"), onclick: () => { state.sim = { index: i, step: 0, score: 0, answered: null, done: false }; renderPractice(); focusPractice(); } })))),
    );
    return;
  }
  const sim = state.sims[state.sim.index];
  const S = state.sim;
  const back = el("button", { class: "btn ghost small", type: "button", text: tr("practice_back"), onclick: () => { state.sim = null; renderPractice(); focusPractice(); } });
  if (S.done) {
    const total = sim.steps.length;
    root.replaceChildren(back,
      el("div", { class: "card", style: undefined },
        el("h2", { class: "page-title", text: L(sim.title) }),
        el("p", { class: "lede", text: tr("practice_score", { n: S.score, total }) }),
        el("div", { class: "actions" },
          el("button", { class: "btn primary", type: "button", text: tr("practice_again"), onclick: () => { state.sim = { index: S.index, step: 0, score: 0, answered: null, done: false }; renderPractice(); focusPractice(); } }),
          el("button", { class: "btn ghost", type: "button", text: tr("tab_check"), onclick: () => showTab("check", true) }))));
    return;
  }
  const step = sim.steps[S.step];
  const prog = el("div", { class: "progress", role: "progressbar", "aria-label": tr("practice_title"), "aria-valuemin": "0", "aria-valuemax": String(sim.steps.length), "aria-valuenow": String(S.step + 1) }, el("span"));
  $("span", prog).style.width = ((S.step + (S.answered != null ? 1 : 0)) / sim.steps.length) * 100 + "%";
  const choices = el("ul", { class: "choices" }, step.choices.map((c, i) => {
    const answered = S.answered != null;
    const cls = answered && (i === S.answered || c.safe) ? (c.safe ? " good" : (i === S.answered ? " bad" : "")) : "";
    return el("li", {}, el("button", { class: "choice" + cls, type: "button", disabled: answered, text: L(c.text), onclick: () => answer(i) }));
  }));
  const parts = [back,
    el("div", { class: "card" },
      el("p", { class: "help", text: tr("practice_step_of", { i: S.step + 1, n: sim.steps.length }) }), prog,
      el("h2", { class: "page-title", text: L(sim.title) }),
      el("div", { class: "phone" }, el("div", { class: "from", text: "SMS / WhatsApp" }), el("div", { class: "bubble", text: L(step.message) })),
      el("p", { class: "label", text: tr("practice_choose") }), choices)];
  if (S.answered != null) {
    const c = step.choices[S.answered];
    const last = S.step === sim.steps.length - 1;
    parts[1].append(
      el("div", { class: "feedback " + (c.safe ? "good" : "bad"), role: "status" }, el("strong", { text: (c.safe ? tr("practice_correct") : tr("practice_wrong")) + ". " }), L(c.feedback)),
      el("div", { class: "actions" }, el("button", { class: "btn primary", type: "button", text: last ? tr("practice_finish") : tr("practice_next"), onclick: () => { if (last) S.done = true; else { S.step++; S.answered = null; } renderPractice(); focusPractice(); } })));
  }
  root.replaceChildren(...parts);
}
function answer(i) {
  const S = state.sim;
  const c = state.sims[S.index].steps[S.step].choices[i];
  if (!c || S.answered != null) return;
  S.answered = i;
  if (c.safe) S.score++;
  renderPractice();
  $(".feedback")?.scrollIntoView({ block: "nearest" });
  $("#practice .feedback + .actions button")?.focus({ preventScroll: true });
}
function focusPractice() { const h = $("#practice h2"); if (h) { h.tabIndex = -1; h.focus(); } }

/* ---------- about ---------- */
const pct = (x) => (x == null ? "n/a" : Math.round(x * 100) + "%");
function renderAbout() {
  const root = $("#about");
  const rows = state.evalSummary.map((e) => el("tr", {},
    el("td", {}, el("strong", { text: L(e.name) }), el("br"), el("span", { class: "tag " + (e.independent ? "ok" : ""), text: `rules v${e.rules_version}` })),
    el("td", { text: `${e.n} (${e.scams} / ${e.legit})` }),
    el("td", {}, el("span", { class: "bar", style: undefined }), `${pct(e.recall)} (${e.tp}/${e.tp + e.fn})`),
    el("td", {}, el("span", { class: "bar warn" }), `${pct(e.false_positive_rate)} (${e.fp}/${e.fp + e.tn})`),
    el("td", { text: L(e.note) })));
  const table = el("div", { class: "table-wrap", tabindex: "0", role: "region", "aria-label": tr("about_eval_title") }, el("table", {},
    el("thead", {}, el("tr", {}, [tr("eval_set"), tr("eval_n") + " (scam / genuine)", tr("eval_recall"), tr("eval_fpr"), tr("eval_note_col")].map((h) => el("th", { scope: "col", text: h })))),
    el("tbody", {}, rows)));
  // bar widths via CSSOM (CSP forbids inline style attributes)
  state.evalSummary.forEach((e, i) => {
    const r = rows[i];
    const bars = r.querySelectorAll(".bar");
    bars[0].style.width = Math.round((e.recall ?? 0) * 80) + "px";
    bars[1].style.width = Math.round((e.false_positive_rate ?? 0) * 80) + "px";
  });
  root.replaceChildren(
    el("h2", { class: "page-title", text: tr("about_title") }),
    el("div", { class: "about-grid" },
      el("div", { class: "card" }, el("h3", { text: tr("about_ai_title") }), el("p", { text: tr("about_ai_body") })),
      el("div", { class: "card" }, el("h3", { text: tr("about_priv_title") }), el("p", { text: tr("about_priv_body") })),
      el("div", { class: "card" }, el("h3", { text: tr("about_limits_title") }), el("p", { text: tr("about_limits_body") }))),
    el("div", { class: "card" }, el("h3", { class: "section-title", text: tr("about_eval_title") }), el("p", { class: "note", text: tr("about_eval_note") }), table));
}

/* ---------- boot ---------- */
async function loadJson(path, fallback) {
  try { const r = await fetch(appUrl(path)); if (r.ok) return await r.json(); } catch { /* offline or missing */ }
  return fallback;
}

async function boot() {
  const params = new URLSearchParams(location.search);
  let lang = (navigator.language || "").toLowerCase().startsWith("hi") ? "hi" : "en";
  try { const s = localStorage.getItem("scamlens.lang"); if (s === "hi" || s === "en") lang = s; } catch { /* ignore */ }
  if (params.get("lang") === "hi" || params.get("lang") === "en") lang = params.get("lang");
  state.lang = lang;

  [state.samples, state.sims, state.evalSummary] = await Promise.all([
    loadJson("data/samples.json", []), loadJson("data/simulations.json", []), loadJson("data/eval_summary.json", []),
  ]);
  try { await loadRules(); } catch { /* the server may be down; retried on first check */ }

  $("#form").addEventListener("submit", (e) => { e.preventDefault(); runCheck($("#msg").value); });
  $("#clearBtn").addEventListener("click", () => { $("#msg").value = ""; updateCounter(); resetCheck(); $("#msg").focus(); });
  $("#msg").addEventListener("input", () => { updateCounter(); resetCheck(); });
  $("#msg").addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && e.key === "Enter") runCheck($("#msg").value); });
  $("#langBtn").addEventListener("click", () => setLang(state.lang === "hi" ? "en" : "hi"));
  const tabs = [...document.querySelectorAll(".tabs [role=tab]")];
  tabs.forEach((b, i) => {
    b.addEventListener("click", () => showTab(b.dataset.tab));
    b.addEventListener("keydown", (e) => {
      const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (d) { e.preventDefault(); showTab(tabs[(i + d + tabs.length) % tabs.length].dataset.tab, true); }
    });
  });
  window.addEventListener("hashchange", () => { const h = location.hash.slice(1); if (["check", "practice", "about"].includes(h) && h !== state.tab) showTab(h); });

  applyI18n();
  $("#checkBtn").disabled = false;
  showTab(["check", "practice", "about"].includes(location.hash.slice(1)) ? location.hash.slice(1) : (params.get("tab") || "check"));

  // deep links used for demos and automated checks: ?sample=kyc&auto=1
  const sid = params.get("sample");
  if (sid) {
    const s = state.samples.find((x) => x.id === sid);
    if (s) { $("#msg").value = s.text; updateCounter(); if (params.get("auto")) await runCheck(s.text); }
  }
  const simIdx = params.get("sim");
  if (simIdx != null && state.sims[Number(simIdx)]) {
    state.sim = { index: Number(simIdx), step: 0, score: 0, answered: null, done: false };
    const pick = params.get("pick");
    if (pick != null) answer(Number(pick));
    renderPractice();
  }
  document.documentElement.dataset.ready = "1";

  if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
    navigator.serviceWorker.register(appUrl("sw.js")).catch(() => { /* optional enhancement */ });
  }
}
boot();
