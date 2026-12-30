"""Writes README.md (what GitHub shows) and preview/index.html (a local look-alike of the profile page).

Run after tools/build.py:  python tools/make_readme.py
"""
import contextlib
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import build as B          # card titles, descriptions and tools come from build.py

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = "hargrh"
EMAIL = "harryhargreavesresearch@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/harryhargreaves"
RESUME = "resume/Harry-Hargreaves-Resume.pdf"

# card slug, repo name, alt text, pin description, language, main card?
PROJECTS = [
    ("grover", "grover-3sat", "Grover 3-SAT. A logic-puzzle solver in Qiskit, run on a real IBM quantum computer.",
     "Grover search for 3-SAT in Qiskit, run on IBM quantum hardware", "Jupyter Notebook", True),
    ("geotunes", "geotunes", "GeoTunes. A city explorer with maps, events, reviews and playlists.",
     "Explore cities through maps, events, reviews and playlists", "JavaScript", True),
    ("tumor", "tumor-nucleus-size", "Tumor nucleus size. Does nucleus size predict a breast cancer diagnosis? 569 samples, in R.",
     "Does nucleus size predict a breast cancer diagnosis? 569 samples, in R", "R", True),
    ("restyle", "restyle-app", "ReStyle. An AI app for reusing old clothes. 1st place, Sustainability, HackRPI.",
     "AI app for reusing old clothes. HackRPI 2025, 1st place Sustainability", "TypeScript", True),
    ("researchpitch", "research-pitch", "ResearchPitch. Research papers turned into short investor podcasts, for a client.",
     "Research papers turned into short investor podcasts. Showcase", "JavaScript", True),
    ("password", "QuantumPasswordCracking", "Password cracking. A team study of Grover's algorithm against password hashes.",
     "Grover's algorithm against password hashes, with IBM Quantum simulations", "Jupyter Notebook", True),
    ("mrs", "quantum-mrs", "MRS simulation. A personal exploration, simulation only.", "", "", False),
    ("drug", "quantum-lens-drug-reactions", "Drug reactions. A free-time exploration of VQE on small molecules, simulator only.", "", "", False),
    ("portfolio", "IS-BQPhy-Optimization-Proj-F25", "Portfolio optimization. Team project with a quantum-inspired optimizer.", "", "", False),
    ("qec", "quantum-center-redesign", "Quantum center redesign. UX research and a Figma prototype.", "", "", False),
    ("fresh", "fresh-n-clean", "Fresh 'n Clean. A laundry pickup and delivery web app, team of six.", "", "", False),
]

def pic(name, alt, attrs):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{alt}" {attrs}></picture>')


def pic_n(name, alt):
    """A full-width image that has a phone-shaped twin (name-narrow-*.svg) for narrow README columns (phones, and tablets where GitHub adds a sidebar)."""
    return (f'<picture><source media="(prefers-color-scheme: dark) and (max-width: 640px), (prefers-color-scheme: dark) and (min-width: 768px) and (max-width: 940px)" srcset="assets/{name}-narrow-dark.svg">'
            f'<source media="(max-width: 640px), (min-width: 768px) and (max-width: 940px)" srcset="assets/{name}-narrow-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{alt}" width="100%"></picture>')


def pic_c(name, alt):
    """A card or strip: 418px wide, with a phone-shaped twin for windows up to 480px (README column under 400px)."""
    return (f'<picture><source media="(max-width: 480px) and (prefers-color-scheme: dark)" srcset="assets/{name}-narrow-dark.svg">'
            f'<source media="(max-width: 480px)" srcset="assets/{name}-narrow-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{alt}" width="418"></picture>')


def link(href, inner):
    return f'<a href="{href}">{inner}</a>'


parts = []
parts.append("<p>" + pic_n("banner", "Harry Hargreaves. Curious, capable, driven. RPI class of 2027, seeking full-time roles from May 2027.") + "</p>")
parts.append('<p align="center">\n' + "\n".join([
    link(f"mailto:{EMAIL}", pic("btn-email", "Email Harry", 'height="46"')),
    link(LINKEDIN, pic("btn-linkedin", "Harry on LinkedIn", 'height="46"')),
    link(RESUME, pic("btn-resume", "Harry's resume (PDF)", 'height="46"')),
]) + "\n</p>")
parts.append("<p>" + pic_n("head-projects", "Projects") + "</p>")
rows = [link(f"https://github.com/{USER}/{repo}", pic_c(f"card-{slug}", alt))
        for slug, repo, alt, _, _, main in PROJECTS if main]
more = [link(f"https://github.com/{USER}/{repo}", pic_c(f"card-{slug}", alt))
        for slug, repo, alt, _, _, main in PROJECTS if not main]
parts.append("<p>\n" + "\n".join(rows) + "\n</p>")
parts.append("<p>\n" + pic_c("learning", "Learning now: IBM Qiskit developer certification") + "\n"
             + pic_c("looking", "Looking for: full-time roles from May 2027") + "\n</p>")
parts.append("<details>\n<summary>More projects and more about me</summary>\n<br>\n\n"
             + "<p>" + pic_n("head-more", "More projects") + "</p>\n"
             + "<p>\n" + "\n".join(more) + "\n</p>\n\n"
             + pic_n("path", "Timeline: RPI, B.S. Information Technology and Web Science, class of 2027. Quantum research at RPI, 2025. HackRPI, 1st place Sustainability. Regeneron co-op, January to August 2026. Next: full-time, May 2027.")
             + "\n\n</details>")

# ---- the same content as real text, for screen readers, search engines and AI tools that cannot read images
REPO = {slug: repo for slug, repo, *_ in PROJECTS}
lines = [f"**{B.NAME.title()}** · {B.WORDS.title()}", "", B.STATUS[0].upper() + B.STATUS[1:] + ".", "",
         f"Learning now: {B.LEARNING_NOW}. Looking for: {B.LOOKING_FOR[0].lower() + B.LOOKING_FOR[1:]}.", "",
         f"Contact: [{EMAIL}](mailto:{EMAIL}) · [LinkedIn]({LINKEDIN}) · [Resume (PDF)]({RESUME})", "", "**Projects**", ""]
for p_ in B.PROJECTS:
    lines.append(f'- [{p_["title"]}](https://github.com/{USER}/{REPO[p_["slug"]]}) ({p_["field"].lower().replace("ux ", "UX ")}): '
                 f'{p_["built"]}. Tools: {p_["tools"].replace(" · ", ", ")}.')
lines += ["", "**Timeline**", ""] + [f"- {a}: {c}" for a, c in B.TIMELINE]
parts.append("<details>\n<summary>Text version of this page</summary>\n<br>\n\n" + "\n".join(lines) + "\n\n</details>")
readme = "\n\n".join(parts) + "\n"
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(readme)

# ---- local preview: same HTML, with a light/dark switch in place of the viewer's system setting
body = re.sub(r'<source media="[^"]*max-width[^"]*"[^>]*>', "", readme)   # preview only: no phone banner
body = re.sub(r'<picture><source media="\(prefers-color-scheme: dark\)" srcset="assets/([^"]+)-dark\.svg"><img src="[^"]+"',
              r'<picture><img class="sw" data-n="\1" src="../assets/\1-light.svg"', body)
body = re.sub(r'href="https://github.com/%s/([^"]+)"' % USER, r'href="project-\1.html"', body)   # preview only: cards open the local project previews
body = body.replace(f'href="{RESUME}"', f'href="../{RESUME}"')
LANG = {"Jupyter Notebook": "#DA5B0B", "TypeScript": "#3178c6", "R": "#198CE7", "JavaScript": "#f1e05a"}
pins = "".join(f'<div class="pin"><a>{repo}</a><p>{desc}</p><span><i style="background:{LANG[lang]}"></i>{lang}</span></div>'
               for _, repo, _, desc, lang, main in PROJECTS if main)
html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Preview: github.com/{USER}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{{--bg:#fff;--bar:#f6f8fa;--border:#d1d9e0;--text:#1f2328;--muted:#59636e;--link:#0969da}}
body.dark{{--bg:#0d1117;--bar:#010409;--border:#3d444d;--text:#f0f6fc;--muted:#9198a1;--link:#4493f8}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 -apple-system,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}}
.bar{{background:var(--bar);border-bottom:1px solid var(--border);padding:12px 24px;display:flex;gap:12px;align-items:center;position:sticky;top:0;z-index:3}}
.bar b{{font-size:15px}} .bar span{{color:var(--muted)}} .bar .sp{{flex:1}}
button{{font:inherit;padding:5px 14px;border-radius:6px;border:1px solid var(--border);background:var(--bg);color:var(--text);cursor:pointer}}
.wrap{{max-width:1280px;margin:24px auto;padding:0 24px;display:grid;grid-template-columns:296px minmax(0,896px);gap:24px;justify-content:center}}
.av{{width:296px;height:296px;border-radius:50%;border:1px solid var(--border);background:#0e5238;color:#9dffd0;display:flex;align-items:center;justify-content:center;font:600 13px ui-monospace,Consolas,monospace;letter-spacing:.1em}}
.side h1{{font-size:24px;line-height:1.25;margin:16px 0 0}} .side .u{{font-size:20px;color:var(--muted);font-weight:300}}
.side p{{margin:14px 0;font-size:16px}} .side .r{{margin:4px 0}} .side .r a{{color:var(--text)}}
.box{{border:1px solid var(--border);border-radius:6px;padding:24px}}
.box .fn{{font:12px ui-monospace,Consolas,monospace;color:var(--muted);margin-bottom:16px}}
.md img{{max-width:100%;height:auto;vertical-align:middle}} .md p{{margin:0 0 16px}} .md picture{{display:inline}}
.md details{{margin-top:16px}} .md summary{{cursor:pointer;font-weight:600}}
h2.s{{font-size:16px;font-weight:400;margin:24px 0 8px}}
.pins{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.pin{{border:1px solid var(--border);border-radius:6px;padding:16px;font-size:12px;color:var(--muted)}}
.pin a{{color:var(--link);font-weight:600;font-size:14px}} .pin p{{margin:8px 0 16px}}
.pin i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;vertical-align:-1px}}
body.phone .wrap{{grid-template-columns:minmax(0,390px)}} body.phone .side .av{{width:96px;height:96px;font-size:9px}} body.phone .pins{{grid-template-columns:1fr}}
@media(max-width:900px){{.wrap{{grid-template-columns:minmax(0,1fr)}}.av{{width:96px;height:96px;font-size:9px}}}}
</style></head>
<body>
<div class="bar"><b>Preview</b><span>github.com/{USER} · local file, nothing is published</span><span class="sp"></span>
<button id="ph">Phone width</button><button id="th">Dark mode</button></div>
<div class="wrap">
  <aside class="side">
    <div class="av">HARRY'S PHOTO</div>
    <h1>Harry Hargreaves</h1><div class="u">{USER}</div>
    <p>Curious · Capable · Driven. Quantum, data and web. RPI '27, seeking full-time roles from May 2027.</p>
    <div class="r">✉ <a>{EMAIL}</a></div><div class="r">in <a>in/harryhargreaves</a></div>
  </aside>
  <main>
    <div class="box"><div class="fn">{USER} / README.md</div><div class="md">
{body}
    </div></div>
    <h2 class="s">Pinned</h2><div class="pins">{pins}</div>
  </main>
</div>
<script>
const set=d=>{{document.body.classList.toggle('dark',d);document.querySelectorAll('img.sw').forEach(i=>i.src='../assets/'+i.dataset.n+(d?'-dark':'-light')+'.svg');document.getElementById('th').textContent=d?'Light mode':'Dark mode'}};
document.getElementById('th').onclick=()=>set(!document.body.classList.contains('dark'));
document.getElementById('ph').onclick=e=>{{const p=document.body.classList.toggle('phone');e.target.textContent=p?'Desktop width':'Phone width'}};
if(location.hash.includes('dark'))set(true); if(location.hash.includes('phone'))document.getElementById('ph').click();
</script>
</body></html>
"""
os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)
with open(os.path.join(ROOT, "preview", "index.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
print("wrote README.md and preview/index.html;", len(re.findall("<picture>", readme)), "images in the README")
