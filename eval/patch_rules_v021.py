"""v0.2 -> v0.2.1: bug fix. Hindi negation boundary no longer relies on \\W (which treats Devanagari letters as non-word)."""
import json

p = "shared/rules.json"
r = json.load(open(p, encoding="utf-8"))
r["version"] = "0.2.1"
r["negation_inside"] = "(^|[\\s,.;:!?।-])(न|ना|नहीं|मत)(?=[\\s,.;:!?।]|$)"
json.dump(r, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok")
