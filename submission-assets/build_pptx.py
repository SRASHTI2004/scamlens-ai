"""Builds an editable PPTX with only the standard library (python-pptx is not installable offline).
Run: python submission-assets/build_pptx.py
"""
import zipfile, pathlib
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

    def footer(self):
        self.box(0.6, 7.0, 9, 0.35, None,
                 [para("NeuralNova  |  Snow Code 2026  |  ScamLens AI  |  Round 1 concept submission", 11, False, MUTED, space=0)],
                 name="Footer")

    def xml(self):
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld>'
                f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{NAVY}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                f'<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                f'{"".join(self.shapes)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


slides = []

# 1 Title
s = Slide(); slides.append(s)
s.box(0, 0, 0.35, 7.5, TEAL, name="Side band")
s.box(0.9, 1.2, 9, 0.5, None, [para("SNOW CODE 2026  |  CYBERSECURITY & DEEPFAKES TRACK", 16, True, TEAL, space=0)], name="Kicker")
i = s._id()
s.shapes.append(
    f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Title {i}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr>'
    f'<p:spPr><a:xfrm><a:off x="{e(0.9)}" y="{e(1.8)}"/><a:ext cx="{e(11)}" cy="{e(1.4)}"/></a:xfrm></p:spPr>'
    f'<p:txBody><a:bodyPr anchor="ctr"><a:normAutofit/></a:bodyPr><a:lstStyle/>{para("ScamLens AI", 60, True, WHITE, space=0)}</p:txBody></p:sp>')
s.box(0.9, 3.3, 11, 1.2, None, [
    para("Think before you pay.", 30, True, TEAL, space=0),
    para("An explainable, privacy-first scam checker for Indian digital-payment users.", 20, False, WHITE)], name="Tagline")
s.box(0.9, 5.4, 11, 1.2, None, [
    para("Team NeuralNova  |  Srashti Choudhary (solo)  |  GitHub: SRASHTI2004", 16, False, MUTED, space=0),
    para("Status: Round 1 concept deck. Prototype is under development; no working demo or accuracy results yet.", 14, False, AMBER)], name="Team")

# 2 Problem
s = Slide("The problem: scams succeed in the moments before a payment"); slides.append(s)
s.box(0.6, 1.6, 4.3, 2.4, PANEL, [
    para("Rs 22,845 crore", 38, True, RED, space=0),
    para("reported lost to cyber financial fraud in India in 2024, up 206% from Rs 7,465 crore in 2023", 15, False, WHITE)], name="Stat 1", anchor="ctr")
s.box(5.1, 1.6, 3.6, 2.4, PANEL, [
    para("36 lakh+", 38, True, AMBER, space=0),
    para("financial cybercrime complaints received in 2024", 15, False, WHITE)], name="Stat 2", anchor="ctr")
s.box(8.9, 1.6, 3.8, 2.4, PANEL, [
    para("Source", 14, True, TEAL, space=0),
    para("Ministry of Home Affairs reply to Lok Sabha (July 2025), as reported by Times of India and Economic Times", 13, False, MUTED)], name="Source", anchor="ctr")
s.card(0.6, 4.3, 6.0, 2.5, "What victims face", [
    "Urgent SMS, WhatsApp and email: 'account blocked', 'KYC expiring'",
    "Impersonation of banks, courier firms, government and relatives",
    "Collect requests disguised as refunds or prizes"], RED)
s.card(6.8, 4.3, 5.9, 2.5, "Why it is hard", [
    "Scams are written in English, Hindi and Hinglish",
    "Users decide in seconds, under pressure",
    "Most tools say 'suspicious' without saying why"], AMBER)

# 3 Solution
s = Slide("Proposed solution: ScamLens AI"); slides.append(s)
s.box(0.6, 1.6, 12.1, 0.9, None, [para(
    "Paste a suspicious message or link and get a clear risk level, the exact phrases that triggered it, and safe next steps, in English or Hindi.",
    19, False, WHITE, space=0)], name="Summary")
s.card(0.6, 2.7, 3.9, 3.0, "1. Check", ["Paste SMS, WhatsApp or email text", "Optional link analysis without opening it", "Runs locally on your own machine"], TEAL)
s.card(4.7, 2.7, 3.9, 3.0, "2. Understand", ["Risk level with stated uncertainty", "Highlighted evidence in the message", "Plain-language reasons"], AMBER)
s.card(8.8, 2.7, 3.9, 3.0, "3. Act safely", ["Verify through official channels", "Where to report in India", "Practice with scam simulations"], RED)
s.box(0.6, 5.95, 12.1, 0.9, PANEL, [para(
    "Design rule: ScamLens never says a message, sender, payment or website is 'safe'. The lowest result is 'no strong warning signs found'.",
    16, True, TEAL, space=0)], name="Rule", anchor="ctr")

# 4 Innovation
s = Slide("Key innovations and differentiation"); slides.append(s)
s.card(0.6, 1.6, 6.0, 2.5, "Explainable by design", [
    "Every score is built from named, inspectable signals",
    "Evidence is highlighted in the original text",
    "Urgency, impersonation, payment pressure, secrecy"], TEAL)
s.card(6.8, 1.6, 5.9, 2.5, "India-specific and bilingual", [
    "UPI collect-request and refund-trap patterns",
    "English, Hindi and mixed-script messages",
    "Reporting guidance for Indian channels"], AMBER)
s.card(0.6, 4.3, 6.0, 2.5, "Privacy-preserving", [
    "Analysis runs locally; no cloud AI required",
    "Links are scored from their text only, never visited",
    "Never asks for OTP, UPI PIN or credentials"], TEAL)
s.card(6.8, 4.3, 5.9, 2.5, "Where it differs from existing tools", [
    "Google Messages: on-device ML, but sends URLs to Google to check; Scam Detection has regional and device limits",
    "ScamLens adds an explanation and a teaching layer"], RED, size=14)

# 5 Users
s = Slide("Target users"); slides.append(s)
s.card(0.6, 1.6, 3.9, 2.6, "UPI-first users", ["First-time and low-experience digital payment users", "Often receive collect requests and KYC scares"], TEAL)
s.card(4.7, 1.6, 3.9, 2.6, "Families and seniors", ["Relatives who forward 'is this real?' messages", "Prefer Hindi and simple wording"], AMBER)
s.card(8.8, 1.6, 3.9, 2.6, "Students and gig workers", ["Targets of fake job, loan and refund offers", "Limited tolerance for lost money"], RED)
s.box(0.6, 4.5, 12.1, 2.2, PANEL, [
    para("Who it is not for", 18, True, TEAL, space=0),
    para("ScamLens is a decision aid, not a replacement for a bank, the police or cybercrime.gov.in. It does not block payments or monitor a phone.", 16, False, WHITE),
    para("It is not production-grade fraud detection.", 16, True, AMBER)], name="Scope", anchor="ctr")

# 6 Workflow
s = Slide("Product workflow: one clear journey"); slides.append(s)
steps = [("1  Paste", "Message text or link, English or Hindi"), ("2  Analyze", "Local rules and link checks run on-device"),
         ("3  See why", "Risk level, highlighted evidence, uncertainty"), ("4  Verify", "Safe steps: official app, helpline, report"),
         ("5  Practice", "Scam simulations to build habits")]
x = 0.6
for k, (h, d) in enumerate(steps):
    col = [TEAL, TEAL, AMBER, RED, TEAL][k]
    s.box(x, 2.0, 2.25, 2.9, PANEL, [para(h, 20, True, col, space=0), para(d, 15, False, WHITE, space=10)], name="Step", line=col)
    if k < 4:
        s.box(x + 2.27, 3.25, 0.2, 0.4, MUTED, geom="rightArrow", name="Arrow")
    x += 2.45
s.box(0.6, 5.3, 12.1, 1.4, None, [
    para("Example risk levels: Strong warning signs  |  Some warning signs  |  No strong warning signs found (not a safety guarantee)", 16, False, MUTED, space=0),
    para("Planned, not yet built. Screenshot upload with OCR is a stretch goal and depends on a free local OCR option.", 14, False, AMBER)], name="Note")

# 7 Architecture
s = Slide("Architecture (planned design)"); slides.append(s)
s.box(0.6, 1.7, 2.6, 1.6, PANEL, [para("Web UI", 18, True, TEAL, space=0), para("Responsive, accessible, EN/HI toggle", 14)], name="UI", line=TEAL)
s.box(3.4, 2.3, 0.35, 0.4, MUTED, geom="rightArrow", name="Arrow")
s.box(3.95, 1.7, 2.6, 1.6, PANEL, [para("FastAPI", 18, True, TEAL, space=0), para("Validation, size limits, no message logging", 14)], name="API", line=TEAL)
s.box(6.75, 2.3, 0.35, 0.4, MUTED, geom="rightArrow", name="Arrow")
s.box(7.3, 1.7, 2.6, 1.6, PANEL, [para("Analysis engine", 18, True, AMBER, space=0), para("Signals, weights, evidence spans", 14)], name="Engine", line=AMBER)
s.box(10.1, 2.3, 0.35, 0.4, MUTED, geom="rightArrow", name="Arrow")
s.box(10.65, 1.7, 2.05, 1.6, PANEL, [para("Report", 18, True, TEAL, space=0), para("Risk, evidence, actions", 14)], name="Report", line=TEAL)
s.card(0.6, 3.7, 4.0, 3.1, "Deterministic signals", ["Urgency and threat phrases", "Impersonation and KYC lures", "UPI collect / refund traps", "Link lexical checks (no fetch)"], AMBER, size=14)
s.card(4.8, 3.7, 3.8, 3.1, "Optional lightweight ML", ["Small local text classifier", "Trained on synthetic data only", "Labeled separately from rules"], TEAL, size=14)
s.card(8.8, 3.7, 3.9, 3.1, "Safeguards", ["Offline fallback is the rules engine", "Input validation and rate limits", "No OTP, PIN or credential fields"], RED, size=14)

# 8 Tech stack
s = Slide("Technology stack"); slides.append(s)
rows = [("Backend", "Python 3.12, FastAPI, Pydantic", "Available locally"),
        ("Frontend", "Dependency-free HTML, CSS and JavaScript", "Planned; React/TypeScript not installable offline"),
        ("Analysis", "Transparent rules + small scikit-learn model", "Planned"),
        ("Storage", "SQLite, opt-in only", "Planned"),
        ("Testing", "pytest, Node built-in test runner, labeled synthetic dataset", "Planned"),
        ("Cost", "Free and open-source tools only; no paid APIs", "Constraint")]
y = 1.65
for a, b, c in rows:
    s.box(0.6, y, 2.3, 0.75, PANEL, [para(a, 17, True, TEAL, space=0)], name="Layer", anchor="ctr")
    s.box(3.0, y, 5.8, 0.75, PANEL, [para(b, 16, False, WHITE, space=0)], name="Tech", anchor="ctr")
    s.box(8.9, y, 3.8, 0.75, PANEL, [para(c, 14, False, AMBER if c.startswith("Planned") else MUTED, space=0)], name="Status", anchor="ctr")
    y += 0.85
s.box(0.6, 6.75, 12.1, 0.3, None, [para("AI vs rules: the rules engine is deterministic analysis. Any ML component will be labeled as such in the product.", 12, False, MUTED, space=0)], name="Note")

# 9 Progress
s = Slide("Current progress (honest status)"); slides.append(s)
s.card(0.6, 1.6, 6.0, 3.2, "Done", [
    "Problem research with sourced Indian fraud statistics",
    "Review of existing scam-detection tools",
    "Concept direction chosen: explainable UPI scam checker",
    "Git repository and project workspace initialized",
    "Python 3.12, FastAPI and pytest verified locally"], TEAL, size=15)
s.card(6.8, 1.6, 5.9, 3.2, "Not yet built", [
    "Analysis engine and API",
    "User interface and screenshots",
    "Labeled evaluation dataset and measured results",
    "Automated test suite"], RED, size=15)
s.box(0.6, 5.1, 12.1, 1.7, PANEL, [
    para("No working demo, screenshots or accuracy figures exist yet, so none are shown in this deck.", 17, True, AMBER, space=0),
    para("Next: build the analysis engine, test on a labeled synthetic dataset, then the paste-and-check interface with Hindi support.", 15, False, WHITE, space=8)],
    name="Status", anchor="ctr")

# 10 Impact
s = Slide("Expected impact and responsible limits"); slides.append(s)
s.card(0.6, 1.6, 6.0, 2.7, "Expected impact (goals, not results)", [
    "Slow down a rushed payment with a clear second opinion",
    "Teach users to recognize recurring scam tactics",
    "Reduce 'is this real?' guesswork for non-technical users"], TEAL)
s.card(6.8, 1.6, 5.9, 2.7, "Roadmap", [
    "Core checker, Hindi and English",
    "Scam-awareness simulations",
    "Local OCR for screenshots, if feasible",
    "Regional languages"], AMBER)
s.card(0.6, 4.5, 12.1, 2.3, "Honest limitations", [
    "Heuristic and synthetic-data based; it can miss scams and flag legitimate messages",
    "Accuracy will be reported only from measured tests on a labeled synthetic set, and is not production-grade",
    "No deepfake detection claims. Sources: MHA via Times of India / Economic Times (2025); Google Messages and Scam Detection help pages"], RED, size=15)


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
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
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
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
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
        z.writestr(f"ppt/slides/_rels/slide{i+1}.xml.rels", rels([("rId1", REL + "/slideLayout", "../slideLayouts/slideLayout1.xml")]))
print("wrote", out, n, "slides")
