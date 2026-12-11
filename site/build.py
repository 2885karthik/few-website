"""Static site generator for the portfolio.

    py site/build.py

Writes index.html, projects/<slug>/index.html, 404.html, sitemap.xml and
robots.txt at the repository root. No dependencies beyond Python 3.
Edit content in site/data.py, artwork in site/art.py and diagrams in
site/diagrams.py, then rebuild."""

import math
import os
import sys
from html import escape as e

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from data import (PERSON, ABOUT, ABOUT_OFF, HERO_STATS, AREAS, AREA_NAME, PROJECTS,  # noqa: E402
                  EXPERIENCE, EDUCATION, SKILLS)
import art  # noqa: E402
import diagrams  # noqa: E402

BY_SLUG = {p["slug"]: p for p in PROJECTS}


def _asset_version():
    """Short hash of the CSS and JS, so browsers never mix old and new files."""
    import hashlib
    h = hashlib.sha1()
    for rel in ("assets/css/site.css", "assets/js/site.js"):
        with open(os.path.join(ROOT, rel), "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:8]


ASSET_V = _asset_version()
FLAG = [p for p in PROJECTS if p.get("flagship")]
MORE = [p for p in PROJECTS if not p.get("flagship")]
for i, p in enumerate(PROJECTS, 1):
    p["n"] = i

ARROW = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'
EXT = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'
DL = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v7M5 7.5 8 10.5l3-3M3.5 13h9" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='7' fill='%230F2A1F'/%3E%3Ctext x='16' y='21' font-family='Arial' font-weight='700' "
           "font-size='12' fill='%238FDDB8' text-anchor='middle'%3EAP%3C/text%3E%3C/svg%3E")

# Marks JS as available, and when the site is opened straight from disk
# (file://) rewrites folder links like projects/ronan/ to .../index.html.
BOOT_JS = """<script>document.documentElement.classList.add('js');
if (location.protocol === 'file:') addEventListener('DOMContentLoaded', () => {
  for (const a of document.querySelectorAll('a[href]')) {
    const h = a.getAttribute('href');
    if (/^[a-z]+:/i.test(h) || h.startsWith('#')) continue;
    const i = h.indexOf('#'), p = i < 0 ? h : h.slice(0, i), f = i < 0 ? '' : h.slice(i);
    if (p.endsWith('/')) a.setAttribute('href', p + 'index.html' + f);
  }
});</script>"""


def nn(n):
    return f"{n:02d}"


def area_str(p):
    return " · ".join(AREA_NAME[a] for a in p["areas"])


# ---------------------------------------------------------------- shell

def page(title, desc, body, root, path, body_class=""):
    url = PERSON["site_url"] + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="{FAVICON}">
<link rel="preload" href="{root}assets/fonts/geist-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{BOOT_JS}
<link rel="stylesheet" href="{root}assets/css/site.css?v={ASSET_V}">
<script defer src="{root}assets/js/site.js?v={ASSET_V}"></script>
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
{nav(root)}
<main id="main">
{body}
</main>
{footer(root)}
</body>
</html>
"""


def nav(root):
    items = [("projects", "projects"), ("experience", "experience"), ("skills", "skills"),
             ("about", "about"), ("contact", "contact")]
    links = "".join(f'<li><a href="{root}#{k}">{v}</a></li>' for k, v in items)
    return f"""<header class="nav" data-nav>
  <div class="wrap nav-inner">
    <a class="mark" href="{root}#top" aria-label="Apratim Phadke, home"><span class="mark-box">AP</span><span class="mark-name">Apratim Phadke</span></a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav-menu">Menu</button>
    <nav id="nav-menu" class="nav-menu" aria-label="Primary">
      <ul>{links}</ul>
      <div class="nav-cv">
        <a class="btn btn-sm" href="{root}{PERSON['resume_vlsi']}">Resume (VLSI/DV)</a>
        <a class="btn btn-sm btn-ink" href="{root}{PERSON['resume_embedded']}">Resume (Embedded)</a>
      </div>
    </nav>
  </div>
</header>"""


def footer(root):
    idx = [("top", "Intro"), ("projects", "Projects"), ("experience", "Experience"),
           ("skills", "Skills"), ("about", "About"), ("contact", "Contact")]
    links = "".join(f'<li><a href="{root}#{k}"><span class="mono">{i:02d}</span> {v}</a></li>'
                    for i, (k, v) in enumerate(idx, 1))
    return f"""<footer class="foot">
  <div class="wrap foot-inner">
    <div>
      <p class="foot-name">Apratim Phadke</p>
      <p class="small foot-sub">Electronics &amp; embedded systems · Pune, India</p>
    </div>
    <ol class="foot-idx">{links}</ol>
    <p class="mono label foot-note">© 2026 Apratim Phadke</p>
  </div>
</footer>"""


def head(num, label, title, note=""):
    n = f'<p class="sec-note">{note}</p>' if note else ""
    return (f'<div class="sec-head reveal"><p class="label mono"><span>{num}</span> {label}</p>'
            f'<h2>{title}</h2>{n}</div>')


def chips(items, cls="chip"):
    return "".join(f'<li class="{cls}">{e(t)}</li>' for t in items)


def img(root, f, alt, cls="", eager=False):
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{root}assets/img/{f}" alt="{e(alt)}" {load} decoding="async">'


# ---------------------------------------------------------------- home

def stack():
    """The flagship projects as a stack of drawn layers (drag to rotate)."""
    n = len(FLAG)
    plates, nums = [], []
    for i, p in enumerate(FLAG):
        href = f"projects/{p['slug']}/"
        area = area_str(p)
        data = (f'data-i="{i}" data-num="{nn(i+1)}" data-title="{e(p["title"])}" data-ident="{e(p["ident"])}" '
                f'data-area="{e(area)}" data-href="{href}" data-fam="{p["family"]}"')
        plates.append(
            f'<a class="plate fam-{p["family"]}" href="{href}" style="--z:{n-1-i}" {data} tabindex="-1" aria-hidden="true">'
            f'<span class="plate-face"><span class="plate-n">L{nn(i+1)}</span>{art.art(p["art"])}'
            f'<span class="plate-t">{e(p["short"].upper())}</span></span>'
            f'<span class="plate-edge"></span><span class="plate-side"></span></a>')
        nums.append(f'<li><a class="sn fam-{p["family"]}" href="{href}" {data}>{nn(i+1)}<span class="sr"> {e(p["title"])}</span></a></li>')
    f0 = FLAG[0]
    return f"""<div class="stack fam-{f0['family']}" data-stack>
  <div class="stage" data-stage aria-hidden="true"><div class="scene">{''.join(plates)}</div><div class="stack-shadow"></div></div>
  <p class="drag-hint mono" aria-hidden="true"><span></span>Drag to rotate · hover a layer</p>
  <div class="readout">
    <ol class="snums" aria-label="Flagship projects">{''.join(nums)}</ol>
    <p class="r-meta mono">Layer <span data-r="num">01</span> / {nn(n)} · <span data-r="area">{e(area_str(f0))}</span></p>
    <p class="r-title"><a data-r="href" href="projects/{f0['slug']}/"><span data-r="title">{e(f0['title'])}</span> {ARROW}</a></p>
    <p class="r-ident mono" data-r="ident">{e(f0['ident'])}</p>
  </div>
</div>"""


def hero():
    p = PERSON
    stats = "".join(
        f'<li class="reveal"><span class="stat-v">{e(v)}</span><span class="stat-l">{e(l)}</span>'
        + (f'<span class="stat-s">{e(s)}</span>' if s else "") + "</li>"
        for v, l, s in HERO_STATS)
    card = [("Name", e(p["name"]), ""), ("Where", e(p["location"]), ""),
            ("Role", e(p["card_role"]), "wide"), ("Stack", e(p["card_stack"]), "wide"),
            ("Links", f'<a href="{p["github"]}" rel="noopener">github</a> · <a href="{p["linkedin"]}" rel="noopener">linkedin</a>', "wide"),
            ("Open to", e(p["card_open"]), "wide"),
            ("Building", f'<a href="projects/{p["building_slug"]}/">{e(p["card_building"])}</a>', "wide")]
    dl = "".join(f'<div class="{c}"><dt>{k}</dt><dd>{v}</dd></div>' for k, v, c in card)
    return f"""<section class="hero" id="top" aria-labelledby="hero-h">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="status"><span class="pulse-dot" aria-hidden="true"></span>{e(p['status'])} · {e(p['cities'])}</p>
      <h1 id="hero-h">{e(p['hero_h1_pre'])}<em class="hl">{e(p['hero_h1_hl'])}</em>.</h1>
      <p class="sub">{e(p['hero_sub'])}</p>
      <div class="tb">
        <div class="tb-ph">{img("", "headshot.webp", "Portrait of Apratim Phadke", eager=True)}</div>
        <dl class="tb-grid">{dl}</dl>
      </div>
      <div class="actions">
        <a class="btn btn-ink" href="{p['resume_vlsi']}">{DL} Resume (VLSI/DV)</a>
        <a class="btn btn-ink" href="{p['resume_embedded']}">{DL} Resume (Embedded)</a>
        <a class="btn" href="{p['github']}" rel="noopener">GitHub</a>
        <a class="btn" href="{p['linkedin']}" rel="noopener">LinkedIn</a>
        <a class="btn" href="mailto:{p['email']}">Email</a>
      </div>
    </div>
    {stack()}
  </div>
  <div class="wrap"><ul class="hero-stats">{stats}</ul></div>
</section>"""


# ---------------------------------------------------------------- project wall
# The projects sit on a curved screen, grouped by main area. Picking an area
# keeps only its projects on the curve; the rest fly back and fade out.

REGION_ORDER = ["fw", "robo", "linux", "si", "tools", "hw"]


def wall_order():
    """Projects sorted so each area forms one block on the curve."""
    return sorted(PROJECTS, key=lambda p: (REGION_ORDER.index(p["areas"][0]), p["n"]))


def wall_panel(p):
    specs = "".join(f'<li><span class="sv">{e(v)}</span><span class="sl">{e(l)}</span></li>' for v, l in p["specs"][:3])
    specs = f'<ul class="wpi-specs">{specs}</ul>' if specs else ""
    status = f'<p class="wpi-status small"><span class="pulse-dot" aria-hidden="true"></span>{e(p["status"])}</p>' if p["status"] else ""
    kind = "Flagship" if p.get("flagship") else "Project"
    return f"""<article class="wpi fam-{p['family']}" data-i="{p['n'] - 1}" hidden>
  <div class="wpi-main">
    <p class="wpi-meta mono"><span class="wpi-n">{nn(p['n'])}</span>{kind} · {e(area_str(p))}</p>
    <h3>{e(p['title'])}</h3>
    <p class="wpi-text">{e(p['tagline'])}</p>
    {status}
  </div>
  <div class="wpi-side">
    {specs}
    <ul class="tags">{chips(p['tags'][:5], 'chip mono')}</ul>
    <a class="btn btn-ink wpi-go" href="projects/{p['slug']}/">Open project {ARROW}</a>
  </div>
</article>"""


def projects():
    filters = f'<button class="flt" aria-pressed="true" data-f="all" data-label="All projects">All <span>{len(PROJECTS)}</span></button>'
    for k, v in AREAS:
        c = sum(1 for p in PROJECTS if k in p["areas"])
        fam = k if k in ("fw", "robo", "linux", "si", "hw") else "hw"
        filters += f'<button class="flt fam-{fam}" aria-pressed="false" data-f="{k}" data-label="{e(v)}">{e(v)} <span>{c}</span></button>'
    tiles = []
    for k, p in enumerate(wall_order()):
        tiles.append(
            f'<li class="wt fam-{p["family"]}" data-k="{k}" data-areas="{" ".join(p["areas"])}">'
            f'<a href="projects/{p["slug"]}/" data-i="{p["n"] - 1}">'
            f'<span class="wt-art">{art.art(p["art"])}</span>'
            f'<span class="wt-n mono">{nn(p["n"])}</span>'
            f'<span class="wt-t">{e(p["short"])}</span>'
            f'<span class="wt-a mono">{e(AREA_NAME[p["areas"][0]])}</span></a></li>')
    panels = "".join(wall_panel(p) for p in PROJECTS)
    return f"""<section class="sec sec-proj" id="projects" aria-labelledby="proj-h">
  <div class="wrap">
    {head("02", "Projects", '<span id="proj-h">Selected work</span>', f"{len(PROJECTS)} projects across firmware, robotics, Linux, silicon and hardware. Hover a tile to read it, or wait and the screen walks you through them.")}
    <div class="filters" role="group" aria-label="Filter projects by area" data-filters>{filters}</div>
    <div class="wall" data-wall>
      <div class="w-stage" data-wstage>
        <ol class="w-tiles" aria-label="All projects">{''.join(tiles)}</ol>
      </div>
      <aside class="w-panel" aria-label="Project details">
        <div class="w-bar" aria-hidden="true"><span class="mono" data-count>All projects · {len(PROJECTS)}</span><span class="w-tour mono" data-tour>Auto-tour</span></div>
        <div class="w-prog" aria-hidden="true"><span></span></div>
        {panels}
      </aside>
    </div>
  </div>
</section>"""


def experience():
    out = []
    for x in EXPERIENCE:
        groups = ""
        for g, items, links in x["groups"]:
            lk = "".join(f'<a class="mono xg-link" href="projects/{s}/">{e(BY_SLUG[s]["short"])} {ARROW}</a>' for s in links)
            groups += (f'<div class="xg reveal"><p class="label mono">{e(g)}</p><ul>'
                       + "".join(f"<li>{e(t)}</li>" for t in items) + f"</ul>{lk}</div>")
        photos = "".join(f'<li>{img("", f, a)}</li>' for f, a in x["photos"])
        legal = f' <span class="muted">({e(x["legal"])})</span>' if x["legal"] else ""
        out.append(f"""<li class="xp fam-{x['family']}">
  <div class="xp-rail" aria-hidden="true"><span class="xp-node"></span></div>
  <div class="xp-main">
    <header class="xp-head reveal">
      <p class="mono label">{e(x['when'])} · {e(x['where'])}</p>
      <h3>{e(x['org'])}{legal}</h3>
      <p class="xp-role">{e(x['role'])}</p>
    </header>
    <div class="xg-grid">{groups}</div>
    <ul class="tags">{chips(x['tags'], 'chip mono')}</ul>
    <ul class="xp-photos reveal" aria-label="Photos from {e(x['org'])}">{photos}</ul>
  </div>
</li>""")
    ed = EDUCATION
    out.append(f"""<li class="xp fam-si">
  <div class="xp-rail" aria-hidden="true"><span class="xp-node"></span></div>
  <div class="xp-main">
    <header class="xp-head reveal">
      <p class="mono label">{e(ed['when'])} · Education</p>
      <h3>{e(ed['school'])}</h3>
      <p class="xp-role">{e(ed['degree'])}</p>
    </header>
    <div class="xg-grid">
      <div class="xg reveal"><p class="label mono">CGPA</p><p class="ed-big">{e(ed['cgpa'])}</p></div>
      <div class="xg reveal"><p class="label mono">Leadership</p><p>{e(ed['role'])}</p></div>
      <div class="xg reveal"><p class="label mono">Coursework</p><ul class="tags">{chips(ed['coursework'], 'chip mono')}</ul></div>
    </div>
  </div>
</li>""")
    return f"""<section class="sec sec-exp" id="experience" aria-labelledby="exp-h">
  <div class="wrap">
    {head("03", "Experience", '<span id="exp-h">Vector Robotics · ifm</span>')}
    <ol class="timeline">{''.join(out)}</ol>
  </div>
</section>"""


SKILL_ICONS = {
    "embedded": '<rect x="7" y="7" width="18" height="18" rx="1.5"/><path d="M11 3v4M16 3v4M21 3v4M11 25v4M16 25v4M21 25v4M3 11h4M3 16h4M3 21h4M25 11h4M25 16h4M25 21h4"/>',
    "firmware": '<path d="M5 9h22M5 16h14M5 23h18"/><path d="M23 13l4 3-4 3"/>',
    "hardware": '<circle cx="9" cy="9" r="3"/><circle cx="23" cy="23" r="3"/><path d="M12 9h6l5 5v6"/><path d="M4 25h8"/>',
    "protocols": '<path d="M3 12h26M3 20h26"/><path d="M8 12v-5M16 20v5M24 12v-5"/>',
    "robotics": '<circle cx="9" cy="23" r="4"/><path d="M12 20l7-9"/><circle cx="20" cy="10" r="3"/><path d="M23 10h6"/>',
    "vlsi": '<path d="M6 26 16 6l10 20"/><path d="M10 18h12"/>',
    "languages": '<path d="M11 9l-6 7 6 7M21 9l6 7-6 7M18 7l-4 18"/>',
    "tools": '<path d="M7 25 19 13M17 7a5 5 0 0 0 8 8l-4-4z"/>',
}


def skills():
    mods = []
    for key, name, fam, items in SKILLS:
        tags, seen = "", []
        for label, slugs in items:
            if slugs:
                t = ", ".join(BY_SLUG[s]["short"] for s in slugs)
                tags += f'<li><a class="sk-tag mono" href="projects/{slugs[0]}/" title="Seen in: {e(t)}">{e(label)}</a></li>'
                seen += [s for s in slugs if s not in seen]
            else:
                tags += f'<li><span class="sk-tag mono">{e(label)}</span></li>'
        seen_html = ", ".join(f'<a href="projects/{s}/">{e(BY_SLUG[s]["short"])}</a>' for s in seen[:4])
        mods.append(f"""<li class="skm fam-{fam} reveal">
  <span class="skm-pin" aria-hidden="true"></span>
  <div class="skm-head"><svg viewBox="0 0 32 32" class="skm-ico" aria-hidden="true">{SKILL_ICONS[key]}</svg><h3>{e(name)}</h3></div>
  <ul class="sk-tags">{tags}</ul>
  {f'<p class="skm-seen small"><span class="label mono">seen in</span> {seen_html}</p>' if seen_html else ''}
</li>""")
    return f"""<section class="sec sec-skills" id="skills" aria-labelledby="sk-h">
  <div class="wrap">
    {head("04", "Skills", '<span id="sk-h">Languages, EDA, protocols</span>')}
    <div class="bus-bar" aria-hidden="true"></div>
    <ul class="skill-grid">{''.join(mods)}</ul>
  </div>
</section>"""


def about():
    paras = "".join(f"<p>{e(t)}</p>" for t in ABOUT)
    return f"""<section class="sec sec-about" id="about" aria-labelledby="ab-h">
  <div class="wrap about-grid">
    <figure class="about-photo reveal">
      {img("", "harness.webp", "Apratim wearing the IMU teleop harness: a small circuit board on the chest with wires running to red-LED modules on both arms")}
      <figcaption class="small">Wearing the teleop harness I built</figcaption>
    </figure>
    <div class="about-copy">
      {head("05", "About", '<span id="ab-h">A little about me</span>')}
      <div class="prose reveal">{paras}<p class="muted">{e(ABOUT_OFF)}</p></div>
    </div>
  </div>
</section>"""


def contact():
    p = PERSON
    rows = [
        ("email", f'<a href="mailto:{p["email"]}">{e(p["email"])}</a>'),
        ("email (college)", f'<a href="mailto:{p["email_college"]}">{e(p["email_college"])}</a>'),
        ("github", f'<a href="{p["github"]}" rel="noopener">github.com/ApratimPhadke {EXT}</a>'),
        ("linkedin", f'<a href="{p["linkedin"]}" rel="noopener">linkedin.com/in/apratimphadke {EXT}</a>'),
        ("resume", f'<a href="{p["resume_vlsi"]}">VLSI/DV {DL}</a> <a href="{p["resume_embedded"]}">Embedded {DL}</a>'),
    ]
    rr = "".join(f'<li><span class="label mono">{k}</span><span class="c-v">{v}</span></li>' for k, v in rows)
    return f"""<section class="sec sec-contact" id="contact" aria-labelledby="ct-h">
  <div class="wrap contact-grid">
    <div>
      {head("06", "Contact", '<span id="ct-h">Email, GitHub, LinkedIn</span>')}
      <p class="lead reveal">{e(p['status'])}: {e(p['card_open'])}.</p>
      <a class="btn btn-ink btn-lg reveal" href="mailto:{p['email']}">Write to me {ARROW}</a>
    </div>
    <ul class="contact-list reveal">{rr}</ul>
  </div>
</section>"""


def build_home():
    body = hero() + projects() + experience() + skills() + about() + contact()
    desc = ("Apratim Phadke: electronics and embedded systems engineer. Firmware, CAN motor control, "
            "and RTL design and verification.")
    return page("Apratim Phadke | Embedded systems, robotics & silicon", desc, body, "", "", "home")


# ---------------------------------------------------------------- project pages

def blk(kind, n, label, inner):
    return (f'<section class="blk blk-{kind} reveal"><div class="blk-label">'
            f'<p class="mono label"><span>{nn(n)}</span> {e(label)}</p></div><div class="blk-body">{inner}</div></section>')


def kronos_layers():
    layers = [("Preemptive tasks", "A · B · C · idle", "t"),
              ("EDF scheduling", "earliest deadline first", "s"),
              ("PendSV context switch", "SysTick → PendSV", "s"),
              ("Cortex-M4 · STM32F407", "TI LaunchPad port", "h")]
    side = [("MPU", "task isolation"), ("DWT", "cycle profiling")]
    ls = "".join(f'<li class="kl kl-{c}" style="--k:{k}"><span class="kl-t">{e(t)}</span><span class="mono kl-s">{e(s)}</span></li>'
                 for k, (t, s, c) in enumerate(layers))
    ss = "".join(f'<li><span class="mono">{e(a)}</span> {e(b)}</li>' for a, b in side)
    return (f'<div class="klayers" data-tilt><ol class="kl-stack">{ls}</ol><ul class="kl-side">{ss}</ul></div>'
            '<p class="kl-ext"><span class="label mono">Extension</span> KRONOS-W: an EDF kernel with a Python schedulability checker.</p>')


def memmap():
    return ('<div class="memmap" data-tilt><div class="mm-col">'
            '<div class="mm mm-app"><span>Application</span><span class="mono">0x08004000</span></div>'
            '<div class="mm mm-boot"><span>Bootloader</span><span class="mono">flash base</span></div></div>'
            '<ul class="mm-notes"><li><span class="mono">CRC32</span> checked before the jump</li>'
            '<li><span class="mono">VALID</span> flag in the image header</li>'
            '<li><span class="mono">PA0</span> held at reset selects bootloader mode</li></ul></div>')


def gallery(root, items, title):
    if not items:
        return ""
    lis = "".join(
        f'<li class="g-it" style="--k:{k}"><a href="{root}assets/img/{f}" data-lightbox data-cap="{e(a)}">'
        f'{img(root, f, a)}</a><p class="g-cap small">{e(a)}</p></li>'
        for k, (f, a) in enumerate(items))
    return f'<ul class="gallery g-n{min(len(items), 4)}" aria-label="{e(title)} images">{lis}</ul>'


def proj_visual(p, root):
    lay = p["layout"]
    if lay == "photo" and p.get("cover"):
        cap = p["gallery"][0][1] if p["gallery"] else ""
        return (f'<figure class="pv pv-photo" data-tilt><div class="pv-frame">{img(root, p["cover"], cap, eager=True)}</div>'
                f'<div class="pv-float">{art.art(p["art"])}</div></figure>')
    if lay == "terminal" and len(p["gallery"]) >= 2:
        g = p["gallery"]
        a, b = (g[-1], g[0]) if p["slug"] == "vrmts-ros2-control" else (g[0], g[1])
        return (f'<figure class="pv pv-term" data-tilt><div class="pv-back">{img(root, b[0], b[1])}</div>'
                f'<div class="pv-front">{img(root, a[0], a[1], eager=True)}</div>'
                f'<div class="pv-float">{art.art(p["art"])}</div></figure>')
    return f'<figure class="pv pv-art" data-tilt><div class="pv-panel">{art.art(p["art"])}</div></figure>'


def build_project(p, idx):
    root = "../../"
    num = nn(p["n"])
    areas = "".join(f'<li class="chip mono">{e(AREA_NAME[a])}</li>' for a in p["areas"])
    syn = "".join(f'<div><dt class="label mono">{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in p["synopsis"])
    links = "".join(f'<a class="btn" href="{u}" rel="noopener">{e(l)} {EXT}</a>' for l, u in p["links"])
    status = f'<p class="status"><span class="pulse-dot" aria-hidden="true"></span>{e(p["status"])}</p>' if p["status"] else ""
    kind = "Flagship" if p.get("flagship") else "Project"

    hero_ = f"""<header class="ph wrap">
  <nav class="crumbs mono" aria-label="Breadcrumb"><a href="{root}#top">intro</a><span>/</span><a href="{root}#projects">projects</a><span>/</span><span aria-current="page">{kind.lower()} {num}</span></nav>
  <div class="ph-grid">
    <div class="ph-copy">
      <p class="ph-num mono">{num}<span> / {len(PROJECTS)}</span></p>
      <h1>{e(p['title'])}</h1>
      <p class="lead">{e(p['tagline'])}</p>
      {status}
      <ul class="tags">{areas}</ul>
      <div class="actions">{links}<a class="btn" href="{root}{PERSON['resume_embedded']}">{DL} Resume</a></div>
    </div>
    {proj_visual(p, root)}
  </div>
  <dl class="synopsis">{syn}<div><dt class="label mono">Stack</dt><dd><ul class="tags">{chips(p['tags'], 'chip mono')}</ul></dd></div></dl>
</header>"""

    specs = ""
    if p["specs"]:
        specs = ('<div class="wrap"><ul class="specband">' + "".join(
            f'<li class="reveal"><span class="sv">{e(v)}</span><span class="sl">{e(l)}</span></li>'
            for v, l in p["specs"]) + "</ul></div>")

    order = list(p["order"])
    if p.get("memmap") and "memmap" not in order:
        order.insert(order.index("built") + 1, "memmap")
    blocks, n = [], 0
    for k in order:
        if k == "gallery" and not p["gallery"]:
            continue
        n += 1
        if k == "problem":
            blocks.append(blk("problem", n, "Problem", f'<p class="pull">{e(p["problem"])}</p>'))
        elif k == "built":
            if p.get("built"):
                rows = "".join(f'<li class="bt"><p class="mono bt-k">{e(a)}</p><p>{e(b)}</p></li>' for a, b in p["built"])
                blocks.append(blk("built", n, "What I built", f'<ul class="bt-grid">{rows}</ul>'))
            else:
                blocks.append(blk("built", n, "What I built", f'<p class="built-p">{e(p["built_text"])}</p>'))
        elif k == "diagram":
            inner = kronos_layers() if p["diagram"] == "kronos" else \
                f'<div class="dg-panel" data-tilt>{diagrams.render(p["diagram"], p["diagram_caption"])}</div>'
            blocks.append(blk("diagram", n, "How it works",
                              f'<figure class="dg-fig">{inner}<figcaption class="mono small">FIG. 1 — {e(p["diagram_caption"])}</figcaption></figure>'))
        elif k == "steps":
            st = "".join(f'<li><span class="st-n mono">{i+1:02d}</span><p class="st-k">{e(a)}</p><p class="small">{e(b)}</p></li>'
                         for i, (a, b) in enumerate(p["steps"]))
            blocks.append(blk("steps", n, p.get("steps_title", "Process"), f'<ol class="steps">{st}</ol>'))
        elif k == "verify":
            v = "".join(f'<li><span class="ok mono" aria-hidden="true">PASS</span><span>{e(t)}</span></li>' for t in p["verify"])
            blocks.append(blk("verify", n, "Verification", f'<div class="evidence"><ul>{v}</ul></div>'))
        elif k == "gallery":
            blocks.append(blk("gallery", n, "Photos", gallery(root, p["gallery"], p["title"])))
        elif k == "note":
            blocks.append(blk("note", n, p["note_title"], f'<p class="note">{e(p["note"])}</p>'))
        elif k == "table":
            t = p["table"]
            th = "".join(f'<th scope="col">{e(h)}</th>' for h in t["head"])
            tr = "".join("<tr>" + f'<th scope="row">{e(r[0])}</th>' + "".join(f'<td class="mono">{e(c)}</td>' for c in r[1:]) + "</tr>"
                         for r in t["rows"])
            blocks.append(blk("table", n, "Results", f'<div class="tbl-wrap"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'))
        elif k == "memmap":
            blocks.append(blk("memmap", n, "Flash layout", memmap()))

    see = "".join(
        f'<li><a class="see fam-{BY_SLUG[s]["family"]}" href="{root}projects/{s}/"><span class="mono">{nn(BY_SLUG[s]["n"])}</span>'
        f'<span>{e(BY_SLUG[s]["title"])}</span>{ARROW}</a></li>' for s in p["see_also"])
    prev_p = PROJECTS[idx - 1]
    next_p = PROJECTS[(idx + 1) % len(PROJECTS)]
    pn = (f'<nav class="pn wrap" aria-label="More projects">'
          f'<a class="pn-a fam-{prev_p["family"]}" href="{root}projects/{prev_p["slug"]}/"><span class="label mono">← previous · {nn(prev_p["n"])}</span><span>{e(prev_p["title"])}</span></a>'
          f'<a class="pn-a pn-next fam-{next_p["family"]}" href="{root}projects/{next_p["slug"]}/"><span class="label mono">next · {nn(next_p["n"])} →</span><span>{e(next_p["title"])}</span></a></nav>')

    body = f"""<article class="proj fam-{p['family']} lay-{p['layout']}">
  <div class="proj-bg" aria-hidden="true"></div>
  {hero_}
  {specs}
  <div class="wrap blocks">{''.join(blocks)}</div>
  <div class="wrap see-wrap"><p class="label mono">See also</p><ul class="see-list">{see}<li><a class="see" href="{root}#projects"><span class="mono">··</span><span>All projects</span>{ARROW}</a></li></ul></div>
  {pn}
</article>"""
    return page(f"{p['title']} | Apratim Phadke", f"{p['tagline']} A project by Apratim Phadke.",
                body, root, f"projects/{p['slug']}/", "projpage")


# Path the site is served from (GitHub Pages project site). The 404 page is
# served at any depth, so its links must be absolute from this base.
BASE_PATH = "/few-website/"


def build_404():
    body = """<section class="sec nf-sec"><div class="wrap">
<p class="label mono"><span>404</span> not found</p>
<h1>This page doesn't exist.</h1>
<p class="lead">Try the project index instead.</p>
<a class="btn btn-ink" href=""" + BASE_PATH + """">Back to the home page</a></div></section>"""
    return page("Not found | Apratim Phadke", "Page not found.", body, BASE_PATH, "404.html", "nf")


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    write("index.html", build_home())
    for i, p in enumerate(PROJECTS):
        write(f"projects/{p['slug']}/index.html", build_project(p, i))
    write("404.html", build_404())
    urls = [PERSON["site_url"]] + [f"{PERSON['site_url']}projects/{p['slug']}/" for p in PROJECTS]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {PERSON['site_url']}sitemap.xml\n")
    print(f"built index + {len(PROJECTS)} project pages")


if __name__ == "__main__":
    main()
