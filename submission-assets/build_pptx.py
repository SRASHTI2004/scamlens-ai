"""Builds an editable PPTX with only the standard library (python-pptx is not installable offline).
Run: python submission-assets/build_pptx.py
"""
import os, pathlib, struct, zipfile
from xml.sax.saxutils import escape

EMU = 914400
W, H = 13.333, 7.5
NAVY, PANEL, TEAL, AMBER, RED, WHITE, MUTED = "0B1F33", "13304D", "19C3A6", "F5A524", "E5484D", "FFFFFF", "A9BCD0"

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')


def e(v):
    return int(round(v * EMU))


def para(text, size=18, bold=False, color=WHITE, align="l", bullet=False, space=6):
    if bullet:
        ppr = (f'<a:pPr marL="285750" indent="-285750" algn="{align}"><a:spcBef><a:spcPts val="{space*100}"/></a:spcBef>'
               f'<a:buClr><a:srgbClr val="{TEAL}"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="&#8226;"/></a:pPr>')
    else:
        ppr = f'<a:pPr algn="{align}"><a:spcBef><a:spcPts val="{space*100}"/></a:spcBef><a:buNone/></a:pPr>'
    run = (f'<a:r><a:rPr lang="en-US" sz="{int(size*100)}" b="{1 if bold else 0}" dirty="0">'
           f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Calibri"/></a:rPr>'
           f'<a:t>{escape(text)}</a:t></a:r>')
    return f'<a:p>{ppr}{run}</a:p>'


class Slide:
    def __init__(self, title=None, notes=None):
        self.shapes = []
        self.images = []
        self.n = 1
        if title:
            self.title(title)
        self.footer()

    def _id(self):
        self.n += 1
        return self.n

    def title(self, text):
        i = self._id()
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Title {i}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="{e(0.6)}" y="{e(0.4)}"/>'
            f'<a:ext cx="{e(12.1)}" cy="{e(0.9)}"/></a:xfrm></p:spPr><p:txBody><a:bodyPr anchor="ctr"><a:normAutofit/></a:bodyPr><a:lstStyle/>'
            f'{para(text, 32, True, WHITE, space=0)}</p:txBody></p:sp>')
        # accent underline
        self.box(0.6, 1.3, 1.2, 0.06, TEAL, name="Accent bar")

    def box(self, x, y, w, h, fill=None, paras=None, geom="rect", line=None, name="Shape", anchor="t", inset=0.15):
        i = self._id()
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
        ln = f'<a:ln w="19050"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>' if line else '<a:ln><a:noFill/></a:ln>'
        body = ''.join(paras) if paras else '<a:p><a:endParaRPr lang="en-US"/></a:p>'
        txbox = ' txBox="1"' if (paras and not fill and not line) else ''
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{escape(name)} {i}"/><p:cNvSpPr{txbox}/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom>{fill_xml}{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{e(inset)}" rIns="{e(inset)}" tIns="{e(0.08)}" bIns="{e(0.08)}" anchor="{anchor}"><a:normAutofit/></a:bodyPr>'
            f'<a:lstStyle/>{body}</p:txBody></p:sp>')

    def card(self, x, y, w, h, head, lines, accent=TEAL, size=15, bullets=True):
        self.box(x, y, w, h, PANEL, name="Card")
        self.box(x, y, 0.08, h, accent, name="Card accent")
        ps = [para(head, 18, True, accent, space=0)] + [para(t, size, False, WHITE, bullet=bullets) for t in lines]
        self.box(x + 0.15, y + 0.05, w - 0.25, h - 0.1, None, ps, name="Card text")

    def title_at(self, text, x, y, w, h, size):
        i = self._id()
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Title {i}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm></p:spPr>'
            f'<p:txBody><a:bodyPr anchor="ctr"><a:normAutofit/></a:bodyPr><a:lstStyle/>{para(text, size, True, WHITE, space=0)}</p:txBody></p:sp>')

    def pic(self, path, x, y, w, h, descr, top=0):
        """Places a PNG scaled to width w and cropped from the bottom to fill height h (keeps aspect ratio)."""
        data = pathlib.Path(path).read_bytes()
        iw, ih = struct.unpack(">II", data[16:24])
        crop_t = round(top * 100000)
        box_ratio = h / w
        vis_h = iw * box_ratio
        crop_b = 0
        if vis_h < ih * (1 - top):
            crop_b = round((1 - top - vis_h / ih) * 100000)
        else:
            h = w * ih * (1 - top) / iw
        self.images.append(data)
        rid = f"rId{len(self.images) + 1}"
        i = self._id()
        self.box(x - 0.04, y - 0.04, w + 0.08, h + 0.08, "2B4A6B", name="Frame")
        self.shapes.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="Picture {i}" descr="{escape(descr)}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:srcRect t="{crop_t}" b="{crop_b}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')

    def footer(self):
        self.box(0.6, 7.0, 9, 0.35, None,
                 [para("NeuralNova  |  Snow Code 2026", 11, False, MUTED, space=0)],
                 name="Footer")

    def xml(self):
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld>'
                f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{NAVY}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                f'<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                f'{"".join(self.shapes)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


exec(compile((pathlib.Path(__file__).parent / "slides_final.py").read_text(encoding="utf-8"), "slides_final.py", "exec"))


# ---------- package ----------
def theme():
    def clr(n, v): return f'<a:{n}><a:srgbClr val="{v}"/></a:{n}>'
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="NeuralNova">'
            f'<a:themeElements><a:clrScheme name="NeuralNova">{clr("dk1","0B1F33")}{clr("lt1","FFFFFF")}{clr("dk2","13304D")}{clr("lt2","A9BCD0")}'
            f'{clr("accent1",TEAL)}{clr("accent2",AMBER)}{clr("accent3",RED)}{clr("accent4","3B82F6")}{clr("accent5","8B5CF6")}{clr("accent6","64748B")}'
            f'{clr("hlink",TEAL)}{clr("folHlink",MUTED)}</a:clrScheme>'
            f'<a:fontScheme name="NeuralNova"><a:majorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
            f'<a:minorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            f'<a:fmtScheme name="Office"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
            f'<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
            f'<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
            f'<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>'
            f'</a:themeElements></a:theme>')


def title_ph(prefix):
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(0.6)}" y="{e(0.4)}"/><a:ext cx="{e(12.1)}" cy="{e(0.9)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US"/><a:t>Click to edit title</a:t></a:r></a:p></p:txBody></p:sp>')


GRP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
       '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def rels(items):
    return (HDR + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
            ''.join(f'<Relationship Id="{i}" Type="{t}" Target="{g}"/>' for i, t, g in items) + '</Relationships>')


master = (f'{HDR}<p:sldMaster {NS}><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{NAVY}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
          f'<p:spTree>{GRP}{title_ph("m")}</p:spTree></p:cSld>'
          '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
          '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
          '<p:txStyles><p:titleStyle><a:lvl1pPr algn="l"><a:defRPr sz="3200" b="1"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:latin typeface="Calibri"/></a:defRPr></a:lvl1pPr></p:titleStyle>'
          '<p:bodyStyle><a:lvl1pPr><a:defRPr sz="1800"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:defRPr></a:lvl1pPr></p:bodyStyle>'
          '<p:otherStyle><a:lvl1pPr><a:defRPr sz="1800"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:defRPr></a:lvl1pPr></p:otherStyle></p:txStyles></p:sldMaster>')

layout = (f'{HDR}<p:sldLayout {NS} type="titleOnly" preserve="1"><p:cSld name="Title Only"><p:spTree>{GRP}'
          f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title 1"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr/>'
          f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US"/><a:t>Click to edit title</a:t></a:r></a:p></p:txBody></p:sp>'
          f'</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')

n = len(slides)
pres = (f'{HDR}<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>' +
        ''.join(f'<p:sldId id="{256+i}" r:id="rId{i+2}"/>' for i in range(n)) +
        f'</p:sldIdLst><p:sldSz cx="{e(W)}" cy="{e(H)}"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')

ct = (HDR + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
      '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
      '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
      '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
      '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
      '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
      '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>' +
      ''.join(f'<Override PartName="/ppt/slides/slide{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(n)) +
      '</Types>')

core = (HDR + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:title>ScamLens AI - NeuralNova - Snow Code 2026</dc:title><dc:creator>Srashti Choudhary</dc:creator></cp:coreProperties>')
app = HDR + '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application></Properties>'

out = pathlib.Path(__file__).parent / "SnowCode2026_NeuralNova.pptx"
candidate = out.with_suffix(".tmp")
with zipfile.ZipFile(candidate, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct)
    z.writestr("_rels/.rels", rels([
        ("rId1", REL + "/officeDocument", "ppt/presentation.xml"),
        ("rId2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties", "docProps/core.xml"),
        ("rId3", REL + "/extended-properties", "docProps/app.xml")]))
    z.writestr("docProps/core.xml", core)
    z.writestr("docProps/app.xml", app)
    z.writestr("ppt/presentation.xml", pres)
    z.writestr("ppt/_rels/presentation.xml.rels", rels(
        [("rId1", REL + "/slideMaster", "slideMasters/slideMaster1.xml")] +
        [(f"rId{i+2}", REL + "/slide", f"slides/slide{i+1}.xml") for i in range(n)]))
    z.writestr("ppt/slideMasters/slideMaster1.xml", master)
    z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([
        ("rId1", REL + "/slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", REL + "/theme", "../theme/theme1.xml")]))
    z.writestr("ppt/slideLayouts/slideLayout1.xml", layout)
    z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1", REL + "/slideMaster", "../slideMasters/slideMaster1.xml")]))
    z.writestr("ppt/theme/theme1.xml", theme())
    for i, sl in enumerate(slides):
        z.writestr(f"ppt/slides/slide{i+1}.xml", sl.xml())
        items = [("rId1", REL + "/slideLayout", "../slideLayouts/slideLayout1.xml")]
        for k, img in enumerate(sl.images):
            name = f"image_s{i+1}_{k+1}.png"
            z.writestr(f"ppt/media/{name}", img)
            items.append((f"rId{k+2}", REL + "/image", f"../media/{name}"))
        z.writestr(f"ppt/slides/_rels/slide{i+1}.xml.rels", rels(items))
os.replace(candidate, out)
print("wrote", out, n, "slides")
