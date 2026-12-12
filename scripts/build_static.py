"""Build the dependency-free public demo. Run from the repository root."""
from pathlib import Path
from shutil import copy2

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "scamlens"
ASSETS = (
    "favicon.svg", "sw.js", "css/styles.css",
    "js/app.js", "js/engine.js", "js/i18n.js", "js/render.js",
    "data/samples.json", "data/simulations.json", "data/eval_summary.json",
)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for asset in ASSETS:
        dst = OUT / asset
        dst.parent.mkdir(parents=True, exist_ok=True)
        copy2(ROOT / "frontend" / asset, dst)
    (OUT / "shared").mkdir(exist_ok=True)
    copy2(ROOT / "shared" / "rules.json", OUT / "shared" / "rules.json")
    index = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    index = index.replace('<html lang="en">', '<html lang="en" data-mode="browser">', 1)
    (OUT / "index.html").write_text(index, encoding="utf-8")
    print(OUT)

if __name__ == "__main__":
    main()
