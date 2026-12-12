"""Verify the public release and add its links without rebuilding the deck."""

import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from xml.sax.saxutils import quoteattr
from zipfile import ZipFile

from build_static import ASSETS, OUT, main as build_static
from package_source import ROOT, main as package_source

OWNER = "SRASHTI2004"
REPO = "scamlens-ai"
REPO_URL = f"https://github.com/{OWNER}/{REPO}"
DEMO_URL = f"https://{OWNER.lower()}.github.io/{REPO}/"
LINKS = (("GitHub Repository", REPO_URL), ("Live Demo", DEMO_URL))
SLIDE = "ppt/slides/slide1.xml"
RELS = "ppt/slides/_rels/slide1.xml.rels"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SLOT = re.compile(r"<!-- public-release -->.*?<!-- /public-release -->", re.S)


def fetch(url):
    request = Request(url, headers={"User-Agent": "ScamLens-release-verifier"})
    with urlopen(request, timeout=15) as response:
        if response.status != 200 or response.url.casefold() != url.casefold():
            raise ValueError(f"Unexpected HTTP result for {url}: {response.status} {response.url}")
        return response.read()


def verify_public_release():
    repo = json.loads(fetch(f"https://api.github.com/repos/{OWNER}/{REPO}"))
    if repo["private"] or repo["html_url"].casefold() != REPO_URL.casefold():
        raise ValueError("GitHub did not return the expected public repository.")
    print(f"Verified public repository: {REPO_URL}")
    build_static()
    for asset in ("", *ASSETS, "shared/rules.json"):
        expected = (OUT / (asset or "index.html")).read_bytes()
        actual = fetch(DEMO_URL + asset)
        if actual.replace(b"\r\n", b"\n") != expected.replace(b"\r\n", b"\n"):
            raise ValueError(f"Published file differs from the local build: {asset or 'index.html'}")
    print(f"Verified public demo and all 11 assets against the local build: {DEMO_URL}")


def link_shape(shape_id, x, label, rid):
    return f'''<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="{label}"/>
<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>
<a:xfrm><a:off x="{x}" y="5740000"/><a:ext cx="1950000" cy="365000"/></a:xfrm>
<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr>
<p:txBody><a:bodyPr wrap="none" lIns="0" rIns="0" tIns="0" bIns="0"/>
<a:lstStyle/><a:p><a:pPr algn="l"><a:buNone/></a:pPr><a:r>
<a:rPr lang="en-US" sz="1600" u="sng"><a:solidFill><a:srgbClr val="19C3A6"/></a:solidFill>
<a:latin typeface="Calibri"/><a:hlinkClick r:id="{rid}"/></a:rPr>
<a:t>{label}</a:t></a:r></a:p></p:txBody></p:sp>'''


def add_deck_links(deck):
    with TemporaryDirectory(dir=deck.parent) as tmp:
        candidate = Path(tmp) / deck.name
        with ZipFile(deck) as source:
            slide = source.read(SLIDE).decode()
            rels = source.read(RELS).decode()
            tree = ET.fromstring(slide)
            existing = {
                run.findtext(A + "t"): click.attrib[f"{{{R}}}id"]
                for run in tree.iter(A + "r")
                if (click := run.find(f"{A}rPr/{A}hlinkClick")) is not None
            }
            targets = {
                rel.attrib["Id"]: rel.attrib["Target"]
                for rel in ET.fromstring(rels)
                if rel.get("Type") == f"{R}/hyperlink" and rel.get("TargetMode") == "External"
            }
            link_status = [targets.get(existing.get(label)) == url for label, url in LINKS]
            if all(link_status):
                return
            if any(label in existing for label, _ in LINKS):
                raise ValueError("The title slide already has a different release hyperlink.")
            shape_id = max(int(shape.get("id")) for shape in tree.iter(P + "cNvPr"))
            rel_id = max(int(n) for n in re.findall(r'Id="rId(\d+)"', rels))
            new_targets = {}
            for index, (label, url) in enumerate(LINKS, 1):
                rid = f"rId{rel_id + index}"
                new_targets[rid] = url
                shape = link_shape(shape_id + index, 786384 + (index - 1) * 2220000, label, rid)
                slide = slide.replace("</p:spTree>", shape + "</p:spTree>", 1)
                relationship = (f'<Relationship Id="{rid}" Type="{R}/hyperlink" '
                                f'Target={quoteattr(url)} TargetMode="External"/>')
                rels = rels.replace("</Relationships>", relationship + "</Relationships>", 1)
            with ZipFile(candidate, "w") as output:
                for entry in source.infolist():
                    edited = {SLIDE: slide.encode(), RELS: rels.encode()}
                    output.writestr(entry, edited.get(entry.filename, source.read(entry)))

        with ZipFile(candidate) as output:
            if output.testzip() is not None:
                raise ValueError("The updated deck failed its ZIP integrity check.")
            relationships = {rel.get("Id"): rel for rel in ET.fromstring(output.read(RELS))}
            links = {}
            for run in ET.fromstring(output.read(SLIDE)).iter(A + "r"):
                click = run.find(f"{A}rPr/{A}hlinkClick")
                if click is None:
                    continue
                rid = click.get(f"{{{R}}}id")
                if rid in new_targets:
                    rel = relationships[rid]
                    if rel.get("TargetMode") != "External" or rel.get("Type") != f"{R}/hyperlink":
                        raise ValueError("The deck link is missing its external hyperlink relationship.")
                    links[run.findtext(A + "t")] = rel.get("Target")
            if links != dict(LINKS):
                raise ValueError("The updated deck links failed verification.")
        candidate.replace(deck)


def main():
    verify_public_release()
    link_line = " · ".join(f"[{label}]({url})" for label, url in LINKS)
    updates = {}
    for name in ("README.md", "SUBMISSION_CHECKLIST.md", "docs/PROJECT_DESCRIPTION.md"):
        path = ROOT / name
        content, count = SLOT.subn(
            f"<!-- public-release -->\n{link_line}\n<!-- /public-release -->", path.read_text(encoding="utf-8")
        )
        if count != 1:
            raise ValueError(f"Expected one public release link section in {name}.")
        updates[path] = content
    add_deck_links(ROOT / "submission-assets/SnowCode2026_NeuralNova.pptx")
    for path, content in updates.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    package_source()
    print("Verified title-slide hyperlinks, updated the release documentation and rebuilt the source ZIP.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ET.ParseError) as error:
        sys.exit(f"Release finalization stopped: {error}")
