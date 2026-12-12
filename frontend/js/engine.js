// ScamLens browser engine: a line-for-line port of backend/scamlens/engine.py.
// Deterministic rules from shared/rules.json. No machine learning. Used as the offline fallback.
// Offsets in the result are Unicode code points, matching the Python engine.

export const MAX_CHARS = 5000;
const FLAGS = "giu";
const HINGLISH = new Set(("aap apna apka aapka apki karo karein kar bhej bhejo bata batao nahi abhi turant jaldi paisa paise khata " +
  "band hai hain mein liye ko ka ki se jayega kiya karna dena wala naya mera tumhara aapko").split(" "));
const TRAIL = ".,;:!?)]}'\"।";

export class InputError extends Error {}

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function lev(a, b) {
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++) {
      cur.push(Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] !== b[j - 1] ? 1 : 0)));
    }
    prev = cur;
  }
  return prev[prev.length - 1];
}

const LEET = { "0": "o", "1": "l", "3": "e", "5": "s", "4": "a", "@": "a" };
const normalizeToken = (t) => Array.from(t).map((c) => LEET[c] ?? c).join("").replaceAll("rn", "m").replaceAll("vv", "w");

function isOfficial(host, official) {
  return official.some((d) => host === d || host.endsWith("." + d));
}

function registrable(host, markers) {
  const l = host.split(".");
  if (l.length <= 2) return host;
  if (l[l.length - 1].length === 2 && markers.includes(l[l.length - 2])) return l.slice(-3).join(".");
  return l.slice(-2).join(".");
}

function parseUrl(raw) {
  const s = raw.replace(/^[a-z][a-z0-9+.-]*:\/\//i, "");
  const low = raw.toLowerCase();
  let cut = s.length;
  for (const ch of "/?#") {
    const i = s.indexOf(ch);
    if (i !== -1) cut = Math.min(cut, i);
  }
  const authority = s.slice(0, cut);
  const hasAt = authority.includes("@");
  const hostport = authority.split("@").pop();
  const host = hostport.replace(/:\d*$/, "").toLowerCase().replace(/\.+$/, "");
  return { host, https: low.startsWith("https://"), http: low.startsWith("http://"), hasAt };
}

function* matches(rx, text) {
  rx.lastIndex = 0;
  for (const m of text.matchAll(rx)) yield m;
}

export function createEngine(rules) {
  const compile = (p) => new RegExp(p, FLAGS);
  const signals = rules.signals.map((s) => [s, s.patterns.map(compile)]);
  const mitigators = rules.mitigators.map((m) => [m, m.patterns.map(compile)]);
  const negBefore = new RegExp(rules.negation_before, "iu");
  const negInside = new RegExp(rules.negation_inside, "iu");
  const cfg = rules.url;
  const tlds = [...cfg.bare_tlds].sort((a, b) => b.length - a.length).join("|");
  const urlRx = new RegExp(
    "(?:https?://|www\\.)[^\\s<>\"']+" + "|" +
      "(?<![@\\w.-])(?:[a-z0-9][a-z0-9-]*\\.)+(?:" + tlds + ")(?![\\w-])(?:[/:?#][^\\s<>\"']*)?",
    "giu",
  );

  function brandHits(host) {
    const out = [];
    const tokens = host.split(/[.-]/).filter(Boolean);
    for (const [bid, b] of Object.entries(cfg.brands)) {
      if (isOfficial(host, b.official)) continue;
      for (const t of tokens) {
        const tn = normalizeToken(t);
        const rest = t.slice(bid.length);
        if (t === bid || tn === bid || (t.startsWith(bid) && bid.length >= 4 && /^\d+$/.test(rest))) { out.push(bid); break; }
        if (bid.length >= 5 && tn.length >= 5 && lev(tn, bid) === 1) { out.push(bid); break; }
      }
    }
    return out;
  }

  function analyzeUrl(item) {
    const p = parseUrl(item.raw);
    const host = p.host;
    const flags = [];
    if (/^\d{1,3}(\.\d{1,3}){3}$/.test(host)) flags.push("ip_host");
    if (p.hasAt) flags.push("at_sign");
    if (host.includes("xn--") || /[^\x00-\x7f]/.test(host)) flags.push("punycode");
    const reg = registrable(host, cfg.second_level_markers);
    if (cfg.shorteners.includes(reg)) flags.push("shortener");
    const tld = host.includes(".") ? host.split(".").pop() : "";
    if (cfg.risky_tlds.includes(tld)) flags.push("risky_tld");
    if (host.split("-").length - 1 >= 3) flags.push("many_hyphens");
    const parts = host.split(".");
    if (parts.length >= 5 || (parts.length >= 4 && reg === parts.slice(-2).join("."))) flags.push("deep_subdomain");
    if (p.http) flags.push("no_https");
    if (host.split(/[.-]/).some((t) => cfg.keywords.includes(t))) flags.push("keyword_host");
    if (item.raw.length > 100) flags.push("long_url");
    if (brandHits(host).length) flags.push("brand_mismatch");
    const officialFor = Object.entries(cfg.brands).filter(([, b]) => isOfficial(host, b.official)).map(([k]) => k);
    return { raw: item.raw, start: item.start, end: item.end, host, flags, officialFor };
  }

  function extractUrls(text) {
    const out = [];
    for (const m of matches(urlRx, text)) {
      let raw = m[0];
      while (raw.length && TRAIL.includes(raw[raw.length - 1])) raw = raw.slice(0, -1);
      if (!raw) continue;
      out.push({ raw, start: m.index, end: m.index + raw.length });
    }
    return out;
  }

  function mentionedBrands(text) {
    const low = text.toLowerCase();
    const out = [];
    for (const [bid, b] of Object.entries(cfg.brands)) {
      if (b.names.some((n) => new RegExp("(?<![a-z0-9])" + esc(n) + "(?![a-z0-9])", "u").test(low))) out.push(bid);
    }
    return out;
  }

  function detectLanguage(text) {
    let deva = 0, latin = 0;
    for (const c of text) {
      const cp = c.codePointAt(0);
      if (cp >= 0x900 && cp <= 0x97f) deva++;
      else if (/[A-Za-z]/.test(c)) latin++;
    }
    if (deva + latin < 3) return "unknown";
    if (deva && latin && deva >= 3 && latin >= 8) return "mixed";
    if (deva > latin) return "hi";
    const words = text.toLowerCase().match(/[a-z]+/g) || [];
    if (words.filter((w) => HINGLISH.has(w)).length >= 3) return "mixed";
    return "en";
  }

  const noisyOr = (ws) => 1 - ws.reduce((p, w) => p * (1 - w), 1);

  function merge(spans) {
    const out = [];
    for (const s of [...spans].sort((a, b) => a.start - b.start || a.end - b.end)) {
      const last = out[out.length - 1];
      if (last && s.start <= last.end) last.end = Math.max(last.end, s.end);
      else out.push({ ...s });
    }
    return out;
  }

  function actions(sigs, parsed, level) {
    const ids = new Set(sigs.map((s) => s.id));
    const a = [];
    if (ids.has("credential_request")) a.push("never_share_secret");
    if (ids.has("collect_trap")) a.push("upi_pin_only_to_pay");
    if (ids.has("authority_threat")) a.push("no_digital_arrest");
    if (ids.has("remote_access") || ids.has("apk_install")) a.push("no_install_apps");
    if (parsed.length) a.push("dont_open_link");
    if (ids.has("relative_in_need")) a.push("call_relative");
    if (level !== "low") a.push("verify_official", "dont_pay_now", "report_1930");
    else a.push("verify_official", "stay_alert");
    return [...new Set(a)];
  }

  function analyze(input) {
    if (typeof input !== "string") throw new InputError("text must be a string");
    if (Array.from(input).length > MAX_CHARS) throw new InputError(`text is longer than ${MAX_CHARS} characters`);
    const text = input.replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, " ");
    if (!text.trim()) throw new InputError("text is empty");
    const flat = text.replace(/[\r\n\t]/g, " ");

    // UTF-16 index -> code point index
    let toCp = (i) => i;
    if (/[\ud800-\udfff]/.test(flat)) {
      const map = new Array(flat.length + 1);
      let cp = 0;
      for (let i = 0; i < flat.length; i++) {
        map[i] = cp;
        const c = flat.charCodeAt(i);
        if (!(c >= 0xdc00 && c <= 0xdfff)) cp++;
      }
      map[flat.length] = cp;
      toCp = (i) => map[i];
    }

    const parsed = extractUrls(flat).map(analyzeUrl);
    const brandsInText = mentionedBrands(flat);

    const mits = [];
    for (const [m, pats] of mitigators) {
      if (m.special === "official_link") {
        if (parsed.length && brandsInText.length && parsed.every((u) => brandsInText.some((b) => u.officialFor.includes(b)))) mits.push(m);
      } else if (pats.some((p) => { p.lastIndex = 0; return p.test(flat); })) mits.push(m);
    }
    const mitigation = Math.min(rules.max_mitigation, 1 - mits.reduce((p, m) => p * (1 - m.reduction), 1));

    const fired = [];
    for (const [s, pats] of signals) {
      const spans = [];
      for (const p of pats) {
        for (const m of matches(p, flat)) {
          if (!m[0].length) continue;
          if (s.negatable) {
            const before = flat.slice(Math.max(0, m.index - 40), m.index);
            if (negBefore.test(before) || negInside.test(m[0])) continue;
          }
          spans.push({ start: m.index, end: m.index + m[0].length });
        }
      }
      if (spans.length) {
        fired.push({
          id: s.id, category: s.category, kind: "text", hard: s.hard,
          weight: s.hard ? s.weight : s.weight * (1 - mitigation), base_weight: s.weight,
          label: s.label, why: s.why, spans: merge(spans),
        });
      }
    }

    const linkSignals = new Map();
    for (const u of parsed) {
      const flags = [...u.flags];
      if (brandsInText.length && !brandsInText.some((b) => u.officialFor.includes(b)) && !flags.includes("brand_mismatch")) flags.push("brand_link_mismatch");
      u.flags = flags;
      for (const f of flags) {
        const d = cfg.flags[f];
        const w = d.hard ? d.weight : d.weight * (1 - mitigation);
        const cur = linkSignals.get(f);
        if (!cur) {
          linkSignals.set(f, {
            id: f, category: "link", kind: "link", hard: d.hard, weight: w, base_weight: d.weight,
            label: d.label, why: d.why, spans: [{ start: u.start, end: u.end }],
          });
        } else cur.spans.push({ start: u.start, end: u.end });
      }
    }
    const sigs = [...fired, ...linkSignals.values()];

    const p = noisyOr(sigs.map((s) => s.weight));
    const score = Math.floor(p * 100 + 0.5);
    const level = p >= rules.thresholds.high ? "high" : p >= rules.thresholds.medium ? "medium" : "low";
    const cpLen = Array.from(flat.trim()).length;
    const lang = detectLanguage(flat);
    const cats = [...new Set(sigs.map((s) => s.category))].sort();
    const hardN = sigs.filter((s) => s.hard).length;
    let confidence = "moderate";
    if (cpLen < 25 || lang === "unknown") confidence = "limited";
    else if (level !== "low" && (cats.length >= 3 || hardN >= 2)) confidence = "higher";

    const unc = ["no_sender_check", "links_not_opened"];
    if (cpLen < 25) unc.push("short_text");
    if (lang === "mixed") unc.push("mixed_language");
    if (lang === "unknown") unc.push("unknown_language");
    if (level === "low") unc.push("low_not_safe");
    if (mits.length) unc.push("mitigated");

    const cpSpan = (sp) => ({ start: toCp(sp.start), end: toCp(sp.end) });
    for (const s of sigs) s.spans = s.spans.map(cpSpan);
    const highlights = sigs
      .flatMap((s) => s.spans.map((sp) => ({ start: sp.start, end: sp.end, category: s.category, signal: s.id })))
      .sort((a, b) => a.start - b.start || (b.end - b.start) - (a.end - a.start));

    return {
      engine: { name: "scamlens-rules", version: rules.version, kind: "deterministic-rules", location: "browser" },
      language: lang,
      risk: { level, score },
      confidence,
      signals: sigs,
      mitigators: mits.map((m) => ({ id: m.id, label: m.label, why: m.why })),
      urls: parsed.map((u) => ({ raw: u.raw, start: toCp(u.start), end: toCp(u.end), host: u.host, flags: u.flags, official_for: u.officialFor })),
      highlights,
      categories: cats,
      uncertainty: unc,
      actions: actions(sigs, parsed, level),
      privacy: { sensitive_number: /(?<!\d)\d{12,19}(?!\d)/.test(flat) },
    };
  }

  return { analyze };
}
