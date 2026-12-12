"""Package source and judge assets with an allowlist and verify a fresh extraction."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import mkdtemp
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "ScamLens_NeuralNova"
ASSETS = ROOT / "submission-assets"
OUTPUT = ASSETS / f"{PROJECT}_source.zip"
INCLUDE = (
    ".gitignore", ".github/workflows/pages.yml",
    "*.md", "requirements.txt", "start.bat", "run_tests.bat",
    "backend/scamlens/*.py", "backend/tests/*.py",
    "frontend/index.html", "frontend/favicon.svg", "frontend/sw.js", "frontend/package.json",
    "frontend/css/*.css", "frontend/js/*.js", "frontend/data/*.json", "frontend/tests/*.mjs",
    "frontend/tests/py_fixture.json", "shared/rules.json", "data/*.json", "eval/*.py", "eval/*.json",
    "scripts/*.py", "scripts/*.ps1", "docs/*.md", "docs/architecture.svg", "docs/screenshots/*.png",
    "submission-assets/build_pptx.py", "submission-assets/slides_final.py",
    "submission-assets/SnowCode2026_NeuralNova.pptx",
)


def main():
    files = sorted({p for pattern in INCLUDE for p in ROOT.glob(pattern) if p.is_file()})
    members = {f"{PROJECT}/{p.relative_to(ROOT).as_posix()}": p for p in files}
    assert all(p.resolve().is_relative_to(ROOT) and not p.is_symlink() for p in files)
    assert len(files) == len(members) and f"{PROJECT}/requirements.txt" in members
    assert f"{PROJECT}/submission-assets/SnowCode2026_NeuralNova.pptx" in members

    workspace = ROOT / ".release-qa"
    workspace.mkdir(exist_ok=True)
    stage = Path(mkdtemp(prefix="zipcheck-", dir=workspace))
    candidate = stage / OUTPUT.name
    with ZipFile(candidate, "w", ZIP_DEFLATED) as archive:
        for member, path in members.items():
            archive.write(path, member)

    destination = stage / PROJECT
    assert not destination.exists()
    with ZipFile(candidate) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) and set(names) == set(members)
        for name in names:
            path = PurePosixPath(name)
            assert not path.is_absolute() and ".." not in path.parts
            assert path.parts[0] == PROJECT and "\\" not in name and ":" not in name
        assert archive.testzip() is None
        print(f"Inspected {len(names)} ZIP members before extraction")
        archive.extractall(stage)
    assert destination.is_dir() and (destination / "backend/scamlens/api.py").is_file()
    for member, source in members.items():
        assert source.read_bytes() == (stage / member).read_bytes(), member
    candidate.replace(OUTPUT)
    print(f"Archive: {OUTPUT}")
    print(f"SHA-256: {sha256(OUTPUT.read_bytes()).hexdigest()}")
    print(f"Extraction verified: {destination}")


if __name__ == "__main__":
    main()
