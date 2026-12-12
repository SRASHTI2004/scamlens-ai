// Pure helpers (no DOM) so they can be unit-tested in Node.
import { t } from "./i18n.js";

// Highest severity first. Used when highlights overlap.
export const CATEGORY_PRIORITY = ["credential", "payment", "threat", "device", "link", "impersonation", "social", "lure", "urgency"];

export function segments(text, highlights) {
  const cps = Array.from(text);
  const cat = new Array(cps.length).fill(null);
  const sig = new Array(cps.length).fill(null);
  const rank = (c) => CATEGORY_PRIORITY.indexOf(c);
  for (const h of highlights) {
    const start = Math.max(0, h.start);
    const end = Math.min(cps.length, h.end);
    for (let i = start; i < end; i++) {
      if (cat[i] === null || rank(h.category) < rank(cat[i])) {
        cat[i] = h.category;
        sig[i] = h.signal;
      }
    }
  }
  const out = [];
  for (let i = 0; i < cps.length; i++) {
    const last = out[out.length - 1];
    if (last && last.category === cat[i] && last.signal === sig[i]) last.text += cps[i];
    else out.push({ text: cps[i], category: cat[i], signal: sig[i] });
  }
  return out;
}

export function meterRange(score, confidence) {
  const spread = { limited: 20, moderate: 12, higher: 8 }[confidence] ?? 12;
  return { lo: Math.max(0, score - spread), hi: Math.min(100, score + spread), at: score };
}

export function sortSignals(signals) {
  return [...signals].sort((a, b) => Number(b.hard) - Number(a.hard) || b.weight - a.weight);
}

export function summaryText(result, lang) {
  const lines = [
    `${t(lang, "summary_title")}: ${t(lang, "level_" + result.risk.level)}`,
    ...sortSignals(result.signals).slice(0, 4).map((s) => `- ${s.label[lang] ?? s.label.en}`),
    ...result.actions.slice(0, 3).map((a) => `* ${t(lang, "act_" + a)}`),
    t(lang, "summary_footer"),
  ];
  return lines.join("\n");
}

export function brandNames(ids) {
  return ids.join(", ");
}
