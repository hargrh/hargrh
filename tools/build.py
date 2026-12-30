"""Builds every image on the profile page, in a light and a dark version.

Text is converted to outlines, so the images need no fonts and no outside
service when GitHub shows them. Run:  python tools/build.py
Edit the CONTENT block below, run again, commit the assets folder.
"""
import os
import textwrap
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- CONTENT
NAME = "HARRY HARGREAVES"
WORDS = "CURIOUS · CAPABLE · DRIVEN"
STATUS = "RPI class of 2027 · seeking full-time roles from May 2027"
CAPTION = "curiosity, always pointing somewhere"
LEARNING_NOW = "IBM Qiskit developer certification"   # change this line, run both tools, commit
LOOKING_FOR = "Full-time roles from May 2027"

# One entry per project. "main" cards are the six on top; the rest sit under "More projects".
# "learned" is optional: fill it in and the card shows a second line.
def P(title, slug, field, icon, built, tools, main=True, learned=""):
    return dict(title=title, slug=slug, field=field, icon=icon, built=built, tools=tools, main=main, learned=learned)


PROJECTS = [
    P("Grover 3-SAT", "grover", "QUANTUM", "circuit",
      "A logic-puzzle solver in Qiskit, run on a real IBM quantum computer",
      "Qiskit · IBM Quantum · Python"),
    P("GeoTunes", "geotunes", "WEB APP", "pin",
      "A city explorer with maps, events, reviews and playlists. Team lead",
      "JavaScript · Node.js · Azure"),
    P("Tumor nucleus size", "tumor", "BIOSTATISTICS", "curve",
      "Does nucleus size predict a breast cancer diagnosis? 569 samples",
      "R · t-test · logistic regression"),
    P("ReStyle", "restyle", "WEB APP", "screen",
      "An AI app for reusing old clothes. 1st place, Sustainability, HackRPI",
      "React · TypeScript · Firebase · Gemini"),
    P("ResearchPitch", "researchpitch", "WEB APP", "podcast",
      "Research papers turned into short investor podcasts, for a client",
      "Next.js · SQLite · AI-assisted build"),
    P("Password cracking", "password", "QUANTUM", "lock",
      "A team study of Grover's algorithm against password hashes, with a paper",
      "Qiskit · IBM Quantum simulators"),
    P("MRS simulation", "mrs", "EXPLORATION", "wave",
      "A personal exploration: the chemistry behind an MRS brain scan, simulated",
      "Qiskit · simulation only", main=False),
    P("Drug reactions", "drug", "EXPLORATION", "molecule",
      "A free-time exploration of VQE on small molecules, with a dashboard",
      "Qiskit Nature · PySCF · simulator only", main=False),
    P("Portfolio optimization", "portfolio", "OPTIMIZATION", "bars",
      "Team project: a quantum-inspired optimizer choosing from 25 real ETFs",
      "BQPhy · Python", main=False),
    P("Quantum center redesign", "qec", "UX DESIGN", "wire",
      "UX research and a Figma prototype for a quantum research center",
      "Figma · interviews · usability tests", main=False),
    P("Fresh 'n Clean", "fresh", "WEB APP", "washer",
      "A laundry pickup and delivery web app, built by a Scrum team of six",
      "PHP · JavaScript · Google Maps", main=False),
]

TIMELINE = [
    ("RPI", "B.S. IT & Web Science, 2027"),
    ("Quantum research", "RPI, 2025"),
    ("HackRPI", "1st place, Sustainability"),
    ("Regeneron co-op", "Jan to Aug 2026"),
    ("Next", "full-time, May 2027"),
]

# ---------------------------------------------------------------- THEMES
THEMES = {
    "dark": dict(bg="#0e5238", grid="#ffffff", grid_op=".12", ink="#ffffff",
                 soft="#ffffff", soft_op=".68", accent="#9dffd0", page_ink="#e6edf3", page_accent="#56d6a0"),
    "light": dict(bg="#f5f8f3", grid="#0e5238", grid_op=".13", ink="#0e5238",
                  soft="#0e5238", soft_op=".72", accent="#0a6e4a", page_ink="#0e5238", page_accent="#0a6e4a"),
}


# ---------------------------------------------------------------- TEXT
class Face:
    def __init__(self, filename):
        self.font = TTFont(os.path.join(HERE, "fonts", filename))
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    def _name(self, ch):
        assert ord(ch) in self.cmap, f"font has no glyph for {ch!r}"
        return self.cmap[ord(ch)]

    def width(self, s, size, ls=0.0):
        k = size / self.upm
        return sum(self.hmtx[self._name(c)][0] * k + ls for c in s) - (ls if s else 0)

    def path(self, s, x, y, size, ls=0.0, anchor="start"):
        k = size / self.upm
        w = self.width(s, size, ls)
        cur = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        d = []
        for c in s:
            name = self._name(c)
            pen = SVGPathPen(self.glyphs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, cur, y)))
            d.append(pen.getCommands())
            cur += self.hmtx[name][0] * k + ls
        return "".join(d)


REG = Face("IBMPlexMono-Regular.ttf")
MED = Face("IBMPlexMono-Medium.ttf")
SEMI = Face("IBMPlexMono-SemiBold.ttf")
BOLD = Face("SpaceGrotesk-Bold.ttf")


def txt(face, s, x, y, size, fill, ls=0.0, anchor="start", op=None):
    o = f' fill-opacity="{op}"' if op else ""
    return f'<path d="{face.path(s, x, y, size, ls, anchor)}" fill="{fill}"{o}/>'


def svg(name, w, h, body, label):
    label = label.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>')
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    return name


def sheet(t, w, h, pid, rx=14):
    """Background with the drafting grid."""
    return (f'<defs><pattern id="{pid}" width="20" height="20" patternUnits="userSpaceOnUse">'
            f'<path d="M20 0H0V20" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["grid_op"]}" stroke-width="1"/></pattern>'
            f'<clipPath id="{pid}c"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
            f'<g clip-path="url(#{pid}c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>'
            f'<rect width="{w}" height="{h}" fill="url(#{pid})"/></g>'
            + (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" stroke="{t["ink"]}" stroke-opacity=".35"/>'
               if t is THEMES["light"] else ""))


ICONS = {
    "circuit": '<path d="M0 15H200M0 35H200M0 55H200"/><rect x="20" y="6" width="18" height="18"/><rect x="62" y="6" width="50" height="58"/><circle cx="150" cy="15" r="4" fill="INK"/><path d="M150 15V55"/><circle cx="150" cy="55" r="8"/>',
    "lock": '<rect x="76" y="30" width="48" height="36"/><path d="M86 30V20a14 14 0 0 1 28 0v10"/><path d="M20 20l10 10-10 10M180 20l-10 10 10 10"/>',
    "screen": '<rect x="40" y="4" width="120" height="62" rx="3"/><path d="M40 18H160M54 30h40M54 42h60M54 54h30M122 30h26v26h-26z"/>',
    "pin": '<path d="M100 66S76 42 76 26a24 24 0 0 1 48 0c0 16-24 40-24 40z"/><circle cx="100" cy="26" r="8"/><path d="M20 60c20-10 40 6 56-4M124 56c20-8 36 8 56 2"/>',
    "podcast": '<rect x="34" y="6" width="44" height="58"/><path d="M42 20h28M42 32h28M42 44h16M114 22v26M128 12v46M142 22v26M156 30v10"/>',
    "wave": '<path d="M10 62H190"/><path d="M10 62h30l8-14 8 14h20l10-50 10 50h24l8-26 8 26h54"/>',
    "molecule": '<circle cx="50" cy="44" r="14"/><circle cx="104" cy="22" r="10"/><circle cx="150" cy="48" r="16"/><path d="M63 38l32-12M113 27l24 13"/>',
    "bars": '<path d="M20 4v62h170"/><path d="M44 66V40M72 66V24M100 66V46M128 66V14M156 66V34" stroke-width="10" stroke-linecap="butt"/>',
    "wire": '<rect x="30" y="4" width="140" height="62" rx="3"/><path d="M30 18H170M44 30h44v26H44zM100 30h56M100 42h56M100 54h30"/>',
    "washer": '<rect x="64" y="2" width="72" height="66" rx="4"/><circle cx="100" cy="42" r="18"/><path d="M74 12h10M92 12h4"/>',
    "curve": '<path d="M20 4v62h170"/><path d="M24 60c50 0 60-48 160-50"/><circle cx="50" cy="56" r="3" fill="INK"/><circle cx="74" cy="50" r="3" fill="INK"/><circle cx="120" cy="22" r="3" fill="INK"/><circle cx="150" cy="16" r="3" fill="INK"/>',
}


# ---------------------------------------------------------------- PIECES
def banner(mode, t):
    W, H = 900, 230
    ink = t["ink"]
    b = sheet(t, W, H, "g" + mode)
    b += txt(MED, "SHEET 01 · ABOUT", 34, 52, 12, ink, ls=1.8, op=".8")
    b += txt(SEMI, NAME, 34, 98, 35, ink, ls=1.2)
    b += txt(MED, WORDS, 34, 138, 19, t["accent"], ls=3.4)
    b += f'<path d="M34 160H536" stroke="{ink}" stroke-opacity=".35" stroke-dasharray="3 5"/>'
    b += txt(REG, STATUS, 34, 190, 14.5, ink, op=".92")
    cx, cy, r = 742, 104, 68
    b += (f'<g fill="none" stroke="{ink}" stroke-width="1.4"><circle cx="{cx}" cy="{cy}" r="{r}"/>'
          f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="23"/>'
          f'<path d="M{cx} {cy-r-16}V{cy+r+16}M{cx-r-20} {cy}H{cx+r+20}" stroke-dasharray="4 5"/>'
          f'<path d="M{cx} {cy}L{cx+50} {cy-46}" stroke="{t["accent"]}" stroke-width="2"/>'
          f'<path d="M{cx-80} 196H{cx+80}M{cx-80} 191V201M{cx+80} 191V201"/></g>'
          f'<circle cx="{cx+50}" cy="{cy-46}" r="4.5" fill="{t["accent"]}"/>')
    b += txt(REG, CAPTION, cx, 214, 11, ink, anchor="middle", op=".85")
    return svg(f"banner-{mode}.svg", W, H, b, f"Harry Hargreaves. Curious, capable, driven. {STATUS}.")


def wrap(face, s, size, maxw, ls=0.0):
    out, cur = [], ""
    for w in s.split():
        trial = (cur + " " + w).strip()
        if cur and face.width(trial, size, ls) > maxw:
            out.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        out.append(cur)
    return out


def fit(face, s, size, maxw, ls=0.0):
    while face.width(s, size, ls) > maxw:
        size -= 0.5
    return size


def banner_narrow(mode, t):
    """The same banner in a phone shape: GitHub scales images down, so the wide one is unreadable there."""
    W, H, x = 400, 222, 26
    ink = t["ink"]
    b = sheet(t, W, H, "gn" + mode)
    b += txt(MED, "SHEET 01 · ABOUT", x, 44, 11.5, ink, ls=1.6, op=".8")
    b += txt(SEMI, NAME, x, 90, fit(SEMI, NAME, 32, W - 2 * x, 1.0), ink, ls=1.0)
    b += txt(MED, WORDS, x, 124, fit(MED, WORDS, 17, W - 2 * x, 2.4), t["accent"], ls=2.4)
    b += f'<path d="M{x} 144H{W - x}" stroke="{ink}" stroke-opacity=".35" stroke-dasharray="3 5"/>'
    first, second = STATUS.split(" · ")
    second = second[0].upper() + second[1:]
    size = min(fit(REG, first, 15, W - 2 * x), fit(REG, second, 15, W - 2 * x))
    b += txt(REG, first, x, 172, size, ink, op=".92")
    b += txt(REG, second, x, 195, size, ink, op=".92")
    cx, cy, r = W - 50, 38, 16
    b += (f'<g fill="none" stroke="{ink}" stroke-width="1.2"><circle cx="{cx}" cy="{cy}" r="{r}"/>'
          f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="5.5"/>'
          f'<path d="M{cx} {cy-r-5}V{cy+r+5}M{cx-r-6} {cy}H{cx+r+6}" stroke-dasharray="3 4"/>'
          f'<path d="M{cx} {cy}L{cx+12} {cy-11}" stroke="{t["accent"]}" stroke-width="1.8"/></g>'
          f'<circle cx="{cx+12}" cy="{cy-11}" r="2.6" fill="{t["accent"]}"/>')
    return svg(f"banner-narrow-{mode}.svg", W, H, b, f"Harry Hargreaves. Curious, capable, driven. {STATUS}.")


def button(mode, t, label):
    W, H = 132, 38
    ink = t["page_ink"]
    b = f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="5" fill="none" stroke="{ink}" stroke-width="1.5"/>'
    b += txt(MED, label + " →", W / 2, 24, 13, ink, anchor="middle")
    return svg(f"btn-{label}-{mode}.svg", W + 16, H + 8, f'<g transform="translate(8 4)">{b}</g>', label)


def heading(mode, t, slug, left, right):
    W, H = 900, 34
    ink = t["page_ink"]
    b = txt(MED, left, 2, 22, 12, ink, ls=1.8)
    lw = MED.width(left, 12, 1.8)
    rw = REG.width(right, 12)
    b += f'<path d="M{lw+18:.0f} 18H{W-rw-18:.0f}" stroke="{ink}" stroke-opacity=".45" stroke-dasharray="3 5"/>'
    b += txt(REG, right, W - 2, 22, 12, ink, anchor="end", op=".8")
    return svg(f"head-{slug}-{mode}.svg", W, H, b, left.title())


def heading_narrow(mode, t, slug, left, right):
    W, H = 400, 52
    ink = t["page_ink"]
    b = txt(MED, left, 2, 20, 13.5, ink, ls=1.8)
    lw = MED.width(left, 13.5, 1.8)
    b += f'<path d="M{lw+16:.0f} 16H{W-2}" stroke="{ink}" stroke-opacity=".45" stroke-dasharray="3 5"/>'
    b += txt(REG, right, 2, 42, 13, ink, op=".8")
    return svg(f"head-{slug}-narrow-{mode}.svg", W, H, b, left.title())


def timeline_narrow(mode, t):
    """The timeline top to bottom, for phones."""
    W, x, step, top = 400, 46, 58, 44
    H = top + step * (len(TIMELINE) - 1) + 46
    ink = t["ink"]
    b = sheet(t, W, H, "tn" + mode)
    ys = [top + step * i for i in range(len(TIMELINE))]
    b += (f'<path d="M{x} {ys[0]}V{ys[-2]}" stroke="{ink}" stroke-width="1.6"/>'
          f'<path d="M{x} {ys[-2]}V{ys[-1]}" stroke="{ink}" stroke-width="1.6" stroke-dasharray="4 6"/>')
    for i, (y, (a, c)) in enumerate(zip(ys, TIMELINE)):
        last = i == len(ys) - 1
        b += (f'<circle cx="{x}" cy="{y}" r="7" fill="{t["bg"]}" stroke="{t["accent"] if last else ink}" stroke-width="2"'
              + (' stroke-dasharray="3 3"' if last else "") + "/>")
        if not last:
            b += f'<circle cx="{x}" cy="{y}" r="2.5" fill="{t["accent"]}"/>'
        b += txt(BOLD, a, x + 26, y - 2, 17, t["accent"] if last else ink)
        b += txt(REG, c, x + 26, y + 17, 13, ink, op=".85")
    return svg(f"path-narrow-{mode}.svg", W, H, b, "Timeline: " + "; ".join(f"{a}, {c}" for a, c in TIMELINE))


def frame(t, W, H, i, field, pid):
    """Card background, border, FIG label and field chip."""
    ink = t["ink"]
    b = sheet(t, W, H, pid, rx=10)
    b += f'<rect x="10" y="10" width="{W-20}" height="{H-20}" rx="3" fill="none" stroke="{ink}" stroke-width="1.4"/>'
    fig = f"FIG. {i:02d}"
    fw = MED.width(fig, 11, 1.4)
    b += f'<rect x="22" y="3" width="{fw+14:.0f}" height="14" fill="{t["bg"]}"/>' + txt(MED, fig, 29, 14, 11, ink, ls=1.4)
    cw = MED.width(field, 10.5, 1.4)
    b += (f'<rect x="{W-26-cw-16:.0f}" y="30" width="{cw+16:.0f}" height="22" rx="11" fill="none" stroke="{t["accent"]}"/>'
          + txt(MED, field, W - 26 - 8, 45, 10.5, t["accent"], ls=1.4, anchor="end"))
    return b


def card(mode, t, i, p):
    W, H = 440, 252 if p["learned"] else 228
    ink = t["ink"]
    b = frame(t, W, H, i, p["field"], f"c{i}{mode}")
    b += (f'<g transform="translate(26 30)" fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
          + ICONS[p["icon"]].replace("INK", ink) + "</g>")
    b += txt(BOLD, p["title"], 26, 134, 23, ink)
    y = 158
    lines = textwrap.wrap(p["built"], 48)
    assert len(lines) <= 2, f'{p["title"]}: description is too long'
    for line in lines:
        b += txt(REG, line, 26, y, 12.5, ink)
        y += 17
    if p["learned"]:
        y += 4
        b += txt(REG, "learned", 26, y, 12.5, ink, op=".62")
        for line in textwrap.wrap(p["learned"], 40)[:2]:
            b += txt(MED, line, 96, y, 12.5, t["accent"])
            y += 17
    b += txt(MED, p["tools"], 26, H - 26, 11.5, t["accent"], ls=.3)
    alt = f'{p["title"]}. {p["built"]}. Tools: {p["tools"]}.'
    return svg(f'card-{p["slug"]}-{mode}.svg', W + 12, H + 12, f'<g transform="translate(6 6)">{b}</g>', alt)


def small(mode, t, i, p):
    W, H = 440, 132
    ink = t["ink"]
    b = frame(t, W, H, i, p["field"], f"s{i}{mode}")
    b += txt(BOLD, p["title"], 26, 48, 19, ink)
    y = 72
    lines = textwrap.wrap(p["built"], 48)
    assert len(lines) <= 2, f'{p["title"]}: description is too long'
    for line in lines:
        b += txt(REG, line, 26, y, 12.5, ink)
        y += 17
    b += txt(MED, p["tools"], 26, H - 22, 11.5, t["accent"], ls=.3)
    alt = f'{p["title"]}. {p["built"]}. Tools: {p["tools"]}.'
    return svg(f'card-{p["slug"]}-{mode}.svg', W + 12, H + 12, f'<g transform="translate(6 6)">{b}</g>', alt)


def strip(mode, t, slug, label, text, pulse, size=14):
    W, H = 440, 70
    ink = t["ink"]
    b = sheet(t, W, H, slug + mode, rx=10)
    b += f'<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="3" fill="none" stroke="{ink}" stroke-opacity=".7" stroke-dasharray="4 5"/>'
    dot = f'<circle cx="30" cy="27" r="4.5" fill="{t["accent"]}">'
    if pulse:
        dot += '<animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/>'
    b += dot + "</circle>"
    b += txt(MED, label, 44, 31, 11.5, t["accent"], ls=1.8)
    assert REG.width(text, size) <= W - 44 - 20, f"{label}: text is too long"
    b += txt(REG, text, 44, 52, size, ink)
    return svg(f"{slug}-{mode}.svg", W + 12, H + 12, f'<g transform="translate(6 6)">{b}</g>', f"{label.title()}: {text}")


NW = 320    # drawn width of the phone-shaped cards


def wrap_tools(s, size, maxw):
    """Wrap a 'a · b · c' tools line without splitting an item."""
    out, cur = [], ""
    for item in s.split(" · "):
        trial = f"{cur} · {item}" if cur else item
        if cur and MED.width(trial, size, .3) > maxw:
            out.append(cur)
            cur = item
        else:
            cur = trial
    out.append(cur)
    return out


def card_narrow(mode, t, i, p):
    """A project card drawn for a phone: larger type on a narrower sheet, text wrapped to fit."""
    W, x, ink = NW, 24, t["ink"]
    inner = W - 2 * x
    body = ""
    if p["main"]:
        body += (f'<g transform="translate({x} 62) scale(.82)" fill="none" stroke="{ink}" stroke-width="1.9" stroke-linecap="round" '
                 f'stroke-linejoin="round">' + ICONS[p["icon"]].replace("INK", ink) + "</g>")
        y = 158
        body += txt(BOLD, p["title"], x, y, fit(BOLD, p["title"], 22, inner), ink)
    else:
        y = 80
        body += txt(BOLD, p["title"], x, y, fit(BOLD, p["title"], 20, inner), ink)
    y += 24
    for line in wrap(REG, p["built"], 13.5, inner):
        body += txt(REG, line, x, y, 13.5, ink)
        y += 18.5
    y += 8
    for line in wrap_tools(p["tools"], 12, inner):
        body += txt(MED, line, x, y, 12, t["accent"], ls=.3)
        y += 17
    H = round(y + 6)
    b = frame(t, W, H, i, p["field"], f"n{i}{mode}") + body
    alt = f'{p["title"]}. {p["built"]}. Tools: {p["tools"]}.'
    return svg(f'card-{p["slug"]}-narrow-{mode}.svg', W + 12, H + 12, f'<g transform="translate(6 6)">{b}</g>', alt)


def strip_narrow(mode, t, slug, label, text, pulse):
    W, H = NW, 72
    ink = t["ink"]
    b = sheet(t, W, H, slug + "n" + mode, rx=10)
    b += f'<rect x="8" y="8" width="{W-16}" height="{H-16}" rx="3" fill="none" stroke="{ink}" stroke-opacity=".7" stroke-dasharray="4 5"/>'
    dot = f'<circle cx="28" cy="27" r="4.5" fill="{t["accent"]}">'
    if pulse:
        dot += '<animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/>'
    b += dot + "</circle>"
    b += txt(MED, label, 42, 31, 12, t["accent"], ls=1.8)
    b += txt(REG, text, 42, 53, fit(REG, text, 14.5, W - 42 - 18), ink)
    return svg(f"{slug}-narrow-{mode}.svg", W + 12, H + 12, f'<g transform="translate(6 6)">{b}</g>', f"{label.title()}: {text}")


def timeline(mode, t):
    W, H = 900, 136
    ink = t["ink"]
    b = sheet(t, W, H, "t" + mode)
    xs = [112, 286, 460, 634, 800]
    b += f'<path d="M40 70H{xs[3]}" stroke="{ink}" stroke-width="1.6"/><path d="M{xs[3]} 70H{xs[4]}" stroke="{ink}" stroke-width="1.6" stroke-dasharray="4 6"/>'
    for n, (x, (a, c)) in enumerate(zip(xs, TIMELINE)):
        last = n == len(xs) - 1
        b += (f'<circle cx="{x}" cy="70" r="7" fill="{t["bg"]}" stroke="{t["accent"] if last else ink}" stroke-width="2"'
              + (' stroke-dasharray="3 3"' if last else "") + "/>")
        if not last:
            b += f'<circle cx="{x}" cy="70" r="2.5" fill="{t["accent"]}"/>'
        b += txt(BOLD, a, x, 46, 16, t["accent"] if last else ink, anchor="middle")
        b += txt(REG, c, x, 100, 11.5, ink, anchor="middle", op=".85")
    return svg(f"path-{mode}.svg", W, H, b, "Timeline: " + "; ".join(f"{a}, {c}" for a, c in TIMELINE))


made = []
for mode, t in THEMES.items():
    made.append(banner(mode, t))
    made.append(banner_narrow(mode, t))
    for label in ("email", "linkedin", "resume"):
        made.append(button(mode, t, label))
    made.append(heading(mode, t, "projects", "SHEET 02 · PROJECTS", "select a card to open the project"))
    made.append(heading(mode, t, "more", "SHEET 03 · MORE PROJECTS", "explorations, team work, design"))
    made.append(heading_narrow(mode, t, "projects", "SHEET 02 · PROJECTS", "select a card to open the project"))
    made.append(heading_narrow(mode, t, "more", "SHEET 03 · MORE PROJECTS", "explorations, team work, design"))
    made.append(timeline_narrow(mode, t))
    for i, p in enumerate(PROJECTS, 1):
        made.append(card(mode, t, i, p) if p["main"] else small(mode, t, i, p))
    made.append(strip(mode, t, "learning", "LEARNING NOW", LEARNING_NOW, True))
    made.append(strip(mode, t, "looking", "LOOKING FOR", LOOKING_FOR, False))
    for i, p in enumerate(PROJECTS, 1):
        made.append(card_narrow(mode, t, i, p))
    made.append(strip_narrow(mode, t, "learning", "LEARNING NOW", LEARNING_NOW, True))
    made.append(strip_narrow(mode, t, "looking", "LOOKING FOR", LOOKING_FOR, False))
    made.append(timeline(mode, t))

total = sum(os.path.getsize(os.path.join(OUT, n)) for n in made)
print(f"built {len(made)} images, {total/1024:.0f} KB in {OUT}")
