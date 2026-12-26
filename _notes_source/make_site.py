#!/usr/bin/env python3
"""Makes the website (GitHub Pages) from the notes PDFs, so anyone can read the
notes in a browser: no account, no app.

It writes, in the repository root:
  index.html                  home page: one card per topic, list of trial-exam questions
  notes/style.css             the look of all pages
  notes/<slug>.html           reading page: contents list, then the PDF's pages one under the other
  notes/img/<slug>/pNN.webp   one picture per page (header, page number and white rest cut off)
  notes/img/cards/*.webp      the small picture on each card (from gen/cards.pdf)

Usage:
  python3 make_site.py               redraw the pictures of every PDF
  python3 make_site.py 14_dfs        redraw only these (names as in build.sh); the others
                                     are redrawn only if their page count changed
All HTML is rewritten every time. build.sh runs this after building the PDFs.
Needs PyMuPDF (import pymupdf) and Pillow with WebP support.
"""
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

import pymupdf
from PIL import Image

import data as da

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "notes"
WIDTH = 1400   # picture width in pixels: sharp on phones, small enough to load fast
QUALITY = 75   # WebP quality
# The part of an A4 page (595 x 842 pt) that can hold text: below the header line, above the page
# number, with 0.3 cm of white left and right (margins: see cmpe371.sty). The empty rest of a page is
# cut off too, so on a phone the notes read like one long page.
BAND = pymupdf.Rect(39.7, 65, 555.6, 780)
AIR = 7        # pt of white kept above and below the printed part

COURSE = "CMPE371 · Analysis of Algorithms · 2026–27 Fall"
ALL_PDF = "00_Course_Info/CMPE371_All_Topics_Lecture_Notes.pdf"
MIDTERM_PDF = "00_Course_Info/tutorial notes for midterm topic (before master method).pdf"

# topic: name in build.sh, slug, PDF, number, title, one line
# extra = the topic is not in the lecture notes (list EXTRA in data.py)
DOCS = [dict(name=name, slug=name.replace("_", "-"), pdf=f"{folder}/{folder}_Lecture_Notes.pdf",
             num=int(name[:2]), title=title, line=line, extra=str(int(name[:2])) in da.EXTRA)
        for name, folder, title, line, _ in da.TOPICS]
EXTRA_TAG = '<span class="extra">extra</span>'
XBOX = '  <p class="xbox"><strong>Extra topic: not in the lecture notes.</strong> Check the exam announcement before you learn it.</p>\n'

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='14' fill='%2314365d'/%3E"
           "%3Cg stroke='%23ffffff' stroke-width='4'%3E%3Cpath d='M32 17 17 45M32 17 47 45' stroke='%237ddc9a'/%3E%3C/g%3E"
           "%3Ccircle cx='32' cy='17' r='8' fill='%23f59a2f'/%3E%3Ccircle cx='17' cy='46' r='8' fill='white'/%3E"
           "%3Ccircle cx='47' cy='46' r='8' fill='white'/%3E%3C/svg%3E")

CSS = """\
:root {
  --bg: #f5f7fa; --card: #ffffff; --ink: #1b2430; --muted: #556270; --line: #dbe2ea;
  --navy: #14365d; --link: #1f5fa8; --btn: #14365d; --soft: #eef3f9;
  --now: #b45f00; --read: #1d62b5; --good: #15803d; --bad: #c62828;
  --extra: #6b3fa0; --extra-bg: #6b3fa0; --extra-soft: #f3eefa;
  --paper: 0 1px 3px rgba(20,40,70,.14), 0 6px 16px rgba(20,40,70,.08);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0e151d; --card: #16202b; --ink: #e6edf3; --muted: #a3b3c2; --line: #2a3747;
    --navy: #0b2440; --link: #8cc4ff; --btn: #2f6db3; --soft: #1b2733;
    --now: #ffb45e; --read: #8cc4ff; --good: #6fd693; --bad: #ff9a94;
    --extra: #cbb0f5; --extra-bg: #7b4fb5; --extra-soft: #221c33;
    --paper: 0 0 0 1px #2a3747;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
       font: 16px/1.55 system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
a { color: var(--link); }
:focus-visible { outline: 3px solid var(--now); outline-offset: 2px; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 20px; }

/* home page */
.top { background: var(--navy); color: #fff; padding: 34px 0 28px; }
.top .course { margin: 0; font-size: .95rem; opacity: .85; letter-spacing: .02em; }
.top h1 { margin: 6px 0 8px; font-size: clamp(1.8rem, 5vw, 2.6rem); line-height: 1.15; }
.top p { margin: 0; max-width: 44em; opacity: .92; }
.tag { display: inline-block; margin-top: 14px; padding: 3px 10px; border: 1px solid rgba(255,255,255,.5);
       border-radius: 999px; font-size: .82rem; }
main.wrap { padding-top: 26px; padding-bottom: 8px; }
section { margin: 0 0 34px; }
h2 { font-size: 1.35rem; margin: 0 0 14px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; }
.card { display: flex; flex-direction: column; background: var(--card); color: inherit; overflow: hidden;
        text-decoration: none; border: 1px solid var(--line); border-radius: 12px; }
.card:hover { border-color: var(--link); }
.card .pic { background: #fff; border-bottom: 1px solid var(--line); height: 148px; padding: 12px 16px;
             display: flex; align-items: center; justify-content: center; }
.card .pic img { max-width: 100%; max-height: 100%; width: auto; height: auto; display: block; }
.card .page { padding: 0; align-items: flex-start; overflow: hidden; }
.card .page img { width: 100%; max-height: none; }
.card .text { display: flex; flex-direction: column; gap: 6px; padding: 13px 16px 14px; flex: 1; }
.card .head { display: flex; align-items: center; gap: 10px; }
.num { flex: none; width: 2rem; height: 2rem; border-radius: 50%; background: var(--soft);
       display: inline-flex; align-items: center; justify-content: center; font-weight: 700; font-size: .95rem; }
.card h3 { margin: 0; font-size: 1.06rem; line-height: 1.3; }
.card p { margin: 0; color: var(--muted); font-size: .94rem; }
.card .foot { margin-top: auto; padding-top: 6px; display: flex; align-items: center; gap: 10px;
              font-size: .9rem; color: var(--muted); }
.card .read { margin-left: auto; background: var(--btn); color: #fff; font-weight: 600;
              padding: 6px 14px; border-radius: 8px; }
.extra { flex: none; display: inline-block; background: var(--extra-bg); color: #fff; font-size: .74rem; font-weight: 700;
         line-height: 1.5; padding: 0 8px; border-radius: 6px; white-space: nowrap; }
.card.x { border-color: var(--extra); } .card.x .num { background: var(--extra-soft); color: var(--extra); }
.card .head .extra { margin-left: auto; }
#extra-topics { color: var(--extra); margin-bottom: 4px; }
.under { margin: 0 0 14px; }
.box { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 16px 20px; }
.box h2 { margin-bottom: 8px; }
.box p { margin: 6px 0; }
.two { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; align-items: start; }
.note { color: var(--muted); font-size: .92rem; }
table.exams { width: 100%; max-width: 760px; border-collapse: collapse; background: var(--card); border: 1px solid var(--line); border-radius: 10px; }
.exams th, .exams td { text-align: left; padding: 7px 12px; border-top: 1px solid var(--line); vertical-align: baseline; }
.exams tr:first-child > * { border-top: 0; }
.exams th[scope=rowgroup] { background: var(--soft); font-size: .95rem; }
.exams td:first-child { white-space: nowrap; width: 5rem; font-weight: 600; }
.exams td:last-child { text-align: right; white-space: nowrap; }
.legend { list-style: none; margin: 8px 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 6px 18px; }
.legend li { display: flex; align-items: center; gap: 7px; font-size: .95rem; }
.sw { flex: none; width: 22px; height: 14px; border-radius: 3px; border: 2px solid; }
.sw.now { background: #ffe2bd; border-color: #e07a00; } .sw.old { background: #d3e5fa; border-color: #1d62b5; }
.sw.good { background: #cdefd6; border-color: #15803d; } .sw.bad { background: #fbd9d7; border-color: #c62828; }
.sw.w, .sw.g, .sw.b { width: 18px; height: 18px; border-radius: 50%; border-color: #1b2430; }
.sw.w { background: #fff; } .sw.g { background: #aeb8c3; } .sw.b { background: #1b2430; box-shadow: 0 0 0 1px var(--line); }
footer { border-top: 1px solid var(--line); padding: 18px 0 34px; color: var(--muted); font-size: .9rem; }
footer p { margin: 6px 0; }

/* reading pages */
.bar { position: sticky; top: 0; z-index: 10; background: var(--navy); color: #fff;
       box-shadow: 0 2px 8px rgba(0,0,0,.18); }
.bar .wrap { max-width: 980px; height: 52px; display: flex; align-items: center; gap: 8px; padding: 0 12px; }
.bar a { color: #fff; text-decoration: none; white-space: nowrap; }
.bar .back { font-weight: 600; padding: 5px 4px; }
.bar .title { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
              font-size: .95rem; opacity: .9; }
.bar .btn { padding: 5px 11px; border-radius: 8px; font-size: .9rem; font-weight: 600;
            background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.35); }
.bar .btn:hover { background: rgba(255,255,255,.24); }
.intro { max-width: 980px; margin: 0 auto; padding: 18px 20px 4px; }
.intro h1 { font-size: 1.45rem; margin: 0 0 4px; line-height: 1.25; }
.intro p { margin: 0; color: var(--muted); font-size: .93rem; }
.toc { max-width: 956px; margin: 12px auto 4px; background: var(--card); border: 1px solid var(--line);
       border-radius: 10px; padding: 10px 18px 12px; scroll-margin-top: 62px; }
.toc h2 { font-size: 1rem; margin: 0 0 4px; }
.toc ul { list-style: none; margin: 0; padding: 0; columns: 2 300px; column-gap: 30px; }
.toc li { break-inside: avoid; }
.toc a { display: flex; gap: 10px; padding: 3px 0; text-decoration: none; line-height: 1.35; }
.toc a:hover .n { text-decoration: underline; }
.toc .n { flex: 1; }
.toc .p { color: var(--muted); font-size: .88rem; font-variant-numeric: tabular-nums; }
.toc .sec a { font-weight: 600; margin-top: 3px; }
.toc .prob a { padding-left: 14px; font-size: .95rem; }
.pill { display: inline-block; font-size: .72rem; font-weight: 700; color: var(--now); border: 1px solid currentColor;
        border-radius: 999px; padding: 0 7px; margin-left: 6px; white-space: nowrap; }
.intro .xbox { margin: 10px 0; padding: 9px 14px; color: var(--ink); font-size: 1rem;
               background: var(--extra-soft); border: 2px dashed var(--extra); border-radius: 8px; }
.xbox strong { color: var(--extra); }
.bar .extra { box-shadow: 0 0 0 1px rgba(255,255,255,.6); }
.toc .extra { margin-left: 6px; }
.toc .legend { margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--line); columns: auto; }
.pages { max-width: 980px; margin: 0 auto; padding: 12px 12px 8px; display: flex; flex-direction: column; gap: 12px; }
.pg { background: #fff; box-shadow: var(--paper); border-radius: 3px; scroll-margin-top: 60px; }
.pg .im { position: relative; }
.pg img { display: block; width: 100%; height: auto; }
.pg .no { display: block; text-align: center; color: #5c6976; font-size: .78rem; line-height: 1; padding: 2px 0 7px; }
.pg .t { position: absolute; left: 0; width: 1px; height: 1px; scroll-margin-top: 60px; }
.pn { max-width: 980px; margin: 0 auto; padding: 14px 12px 44px; display: flex; flex-wrap: wrap; gap: 10px;
      justify-content: space-between; }
.pn a { flex: 1 1 200px; background: var(--card); border: 1px solid var(--line); border-radius: 10px;
        padding: 10px 14px; text-decoration: none; font-weight: 600; }
.pn a:hover { border-color: var(--link); }
.pn .next { text-align: right; }
.pn small { display: block; font-weight: 400; color: var(--muted); }
@media (max-width: 600px) {
  .pages { padding: 8px 6px; gap: 8px; }
  .toc { margin-left: 6px; margin-right: 6px; padding: 10px 14px 12px; }
  .exams th, .exams td { padding: 7px 9px; }
  .exams td:first-child { width: 4rem; }
}
@media (max-width: 480px) {
  .bar .title { display: none; }
  .bar .back { margin-right: auto; }
}
"""

LEGEND = """<ul class="legend">
{pad}<li><span class="sw now"></span>now</li>
{pad}<li><span class="sw old"></span>older value we read</li>
{pad}<li><span class="sw good"></span>taken, answer</li>
{pad}<li><span class="sw bad"></span>rejected</li>{more}
</ul>"""
VERTICES = """
{pad}<li><span class="sw w"></span>not found yet</li>
{pad}<li><span class="sw g"></span>found, still open</li>
{pad}<li><span class="sw b"></span>finished</li>"""

e = html.escape


def url(path):
    return e(quote(path))


def legend(vertices, pad="  "):
    return LEGEND.format(pad=pad, more=VERTICES.format(pad=pad) if vertices else "")


def math(s):
    """The few formulas of data.EXAMS as HTML."""
    s = s.replace("\\,", "").replace("\\sqrt n", "√n").replace("\\lg", " lg ").replace("{", "").replace("}", "")
    s = re.sub(r"\^([\d.]+)", r"<sup>\1</sup>", s)
    s = re.sub(r"\s+", " ", s).replace("=", " = ").replace("+", " + ").replace("  ", " ")
    return re.sub(r"(?<![A-Za-z])([Tn])(?![A-Za-z])", r"<i>\1</i>", s)


def head(title, description, css_href):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{css_href}">
</head>
"""


def strip(page):
    """The printed part of a page, as a rectangle over the full width of BAND."""
    z = 1.0
    band = pymupdf.Rect(0, BAND.y0, page.rect.width, BAND.y1)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=band, colorspace=pymupdf.csGRAY, alpha=False)
    img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    x0, y0, x1, y1 = (v / z for v in img.point(lambda v: 255 if v < 245 else 0).getbbox())
    y0, y1 = y0 + BAND.y0, y1 + BAND.y0
    if x0 < BAND.x0 or x1 > BAND.x1 or y1 > BAND.y1 - 2:
        print(f"  warning: page {page.number + 1} prints outside the kept area ({x0:.0f}, {y0:.0f}, {x1:.0f}, {y1:.0f}); widen BAND in make_site.py")
    return pymupdf.Rect(BAND.x0, max(BAND.y0, y0 - AIR), BAND.x1, min(BAND.y1, y1 + AIR))


def picture(page, clip, width, path):
    zoom = width / clip.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
    Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(path, "WEBP", quality=QUALITY, method=6)


def render(pdf, slug, strips):
    folder = OUT / "img" / slug
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("p*.webp"):
        old.unlink()
    for i, page in enumerate(pdf):
        picture(page, strips[i], WIDTH, folder / f"p{i + 1:02d}.webp")


def render_cards():
    """gen/cards.pdf has one small picture per topic, in the order of data.TOPICS."""
    folder = OUT / "img" / "cards"
    folder.mkdir(parents=True, exist_ok=True)
    sizes = {}
    with pymupdf.open(HERE / "gen" / "cards.pdf") as pdf:
        assert pdf.page_count == len(DOCS), "cards.pdf must have one page per topic"
        for doc, page in zip(DOCS, pdf):
            path = folder / f"{doc['num']:02d}.webp"
            r = page.rect
            zoom = min(520 / r.width, 250 / r.height)          # twice the size on the page: sharp on phones
            picture(page, r, r.width * zoom, path)
            with Image.open(path) as im:
                sizes[doc["slug"]] = (path.name, im.width, im.height)
    path = folder / "all.webp"
    with pymupdf.open(ROOT / ALL_PDF) as pdf:                               # top of its contents page
        picture(pdf[0], pymupdf.Rect(42, 62, 553, 298), 520, path)
        sizes["all"] = (pdf.page_count, *Image.open(path).size)
    return sizes


def contents(pdf, strips):
    """The PDF's bookmarks: (kind, text, page, place in % of the picture, id)."""
    out, sec = [], 0
    for level, text, page, dest in pdf.get_toc(simple=False):
        text = " ".join(text.split())
        y = pdf[page - 1].rect.height - dest["to"].y                    # 'to' counts from the page bottom
        r = strips[page - 1]
        y = max(0.0, min(100.0, (y - 3 - r.y0) / r.height * 100))
        m = re.match(r"Problem (\d+)\.(\d+): (.*)", text)
        if m:
            name = m[3].removesuffix(" (extra)")                        # the PDF bookmark says it in words, the page with a label
            out.append(("prob", f"{m[1]}.{m[2]} {name}", page, y, f"problem-{m[1]}-{m[2]}"))
        else:
            sec += 1
            out.append(("sec", text, page, y, f"part-{sec}"))
    return out


def reader_html(doc, toc, sizes, prev_doc, next_doc):
    n_pages = len(sizes)
    slug, num, title = doc["slug"], doc["num"], doc["title"]
    exams = {}
    for ex, q, _, _, prob in da.EXAMS:
        exams.setdefault(prob, []).append(f"Trial Exam {ex}, {q}")
    out = [head(f"{num} · {title}{' (extra)' if doc['extra'] else ''} – CMPE371 notes",
                f"CMPE371 Analysis of Algorithms study notes. {'Extra topic, not in the lecture notes. ' if doc['extra'] else ''}{title}: {doc['line']}", "style.css")]
    out.append(f"""<body>
<header class="bar"><div class="wrap">
  <a class="back" href="../index.html">‹ All topics</a>
  {EXTRA_TAG if doc["extra"] else ""}<span class="title">{num} · {e(title)}</span>
  <a class="btn" href="#contents">Contents</a>
  <a class="btn" href="../{url(doc['pdf'])}" download>PDF</a>
</div></header>
<div class="intro">
  <h1>{num} · {e(title)}</h1>
{XBOX if doc["extra"] else ""}  <p>{n_pages} pages. On a phone, turn it sideways or pinch to zoom.</p>
</div>
<nav class="toc" id="contents" aria-label="Contents">
  <h2>Contents</h2>
  <ul>
""")
    for kind, text, page, _, tid in toc:
        pills = exams.get(text.split()[0], []) if kind == "prob" and "Trial Exam" not in text else []
        label = ' <span class="extra">not in the lecture notes</span>' if kind == "prob" and text.split()[0] in da.EXTRA else ""
        out.append(f'    <li class="{kind}"><a href="#{tid}"><span class="n">{e(text)}{label}' + "".join(f' <span class="pill">{e(x)}</span>' for x in pills)
                   + f'</span><span class="p">{page}</span></a></li>\n')
    out.append("  </ul>\n")
    if num >= 7:
        out.append("  " + legend(num in (13, 14, 17), "    ").replace("\n</ul>", "\n  </ul>") + "\n")
    out.append('</nav>\n<main class="pages">\n')
    for i in range(1, n_pages + 1):
        lazy = "" if i < 2 else ' loading="lazy"'
        here = [t for t in toc if t[2] == i]
        alt = f"Page {i} of {n_pages}" + (": " + "; ".join(t[1] for t in here) if here else "")
        w, h = sizes[i - 1]
        out.append(f'  <div class="pg" id="p{i}"><div class="im"><img src="img/{slug}/p{i:02d}.webp" width="{w}" height="{h}" alt="{e(alt)}"{lazy} decoding="async">'
                   + "".join(f'<span class="t" id="{t[4]}" style="top:{t[3]:.2f}%"></span>' for t in here)
                   + f'</div><span class="no" aria-hidden="true">{i}</span></div>\n')
    out.append('</main>\n<nav class="pn" aria-label="Other topics">\n')
    if prev_doc:
        out.append(f'  <a href="{prev_doc["slug"]}.html"><small>‹ Previous</small>{prev_doc["num"]} · {e(prev_doc["title"])}{" " + EXTRA_TAG if prev_doc["extra"] else ""}</a>\n')
    out.append('  <a href="../index.html"><small>Back to</small>All topics</a>\n')
    if next_doc:
        out.append(f'  <a class="next" href="{next_doc["slug"]}.html"><small>Next ›</small>{next_doc["num"]} · {e(next_doc["title"])}{" " + EXTRA_TAG if next_doc["extra"] else ""}</a>\n')
    out.append("</nav>\n</body>\n</html>\n")
    return "".join(out)


def card(href, pic, number, title, line, n_pages, button="Read", attr="", kind="", extra=False):
    name, w, h = pic
    num = f'<span class="num">{number}</span>' if number else ""
    return (f'      <a class="card{" x" if extra else ""}" href="{href}"{attr}>\n'
            f'        <div class="pic{kind}"><img src="notes/img/cards/{name}" width="{w}" height="{h}" alt=""></div>\n'
            f'        <div class="text">\n'
            f'          <div class="head">{num}<h3>{e(title)}</h3>{EXTRA_TAG if extra else ""}</div>\n'
            f'          <p>{e(line)}</p>\n'
            f'          <div class="foot"><span>{n_pages} pages</span><span class="read">{button}</span></div>\n'
            f'        </div>\n      </a>\n')


def exam_rows(known):
    slug = {d["num"]: d["slug"] for d in DOCS}
    out, last = [], None
    for ex, q, what, formula, prob in da.EXAMS:
        if ex != last:
            out.append(f'{"      </tbody>" + chr(10) if last else ""}      <tbody>\n        <tr><th colspan="3" scope="rowgroup">Trial Exam {ex}</th></tr>\n')
        last = ex
        t, p = prob.split(".")
        tid = f"problem-{t}-{p}"
        if tid not in known:
            sys.exit(f"data.EXAMS points to problem {prob}, but no PDF has it")
        out.append(f'        <tr><td>{e(q)}</td><td>{e(what)}{": " + math(formula) if formula else ""}</td>'
                   f'<td><a href="notes/{slug[int(t)]}.html#{tid}">Problem {prob}</a></td></tr>\n')
    out.append("      </tbody>\n")
    return "".join(out)


def home_html(pages, pics, known):
    cards, extra_cards = ("".join(card(f"notes/{d['slug']}.html", pics[d["slug"]], d["num"], d["title"], d["line"], pages[d["slug"]], extra=x)
                                  for d in DOCS if d["extra"] == x) for x in (False, True))
    n_all, w, h = pics["all"]
    cards += card(url(ALL_PDF), ("all.webp", w, h), None, "All topics in one PDF", "With a contents list, the table of trial-exam questions and the extra topics.",
                  n_all, "Download", " download", " page")
    extra_section = f"""
  <section aria-labelledby="extra-topics">
    <h2 id="extra-topics">Extra topics: not in the lecture notes</h2>
    <p class="under">They are not in the slides, not in the class photos and not in the trial exams.
       Check the exam announcement before you learn them.</p>
    <div class="grid">
{extra_cards}    </div>
  </section>
""" if extra_cards else ""
    return head("CMPE371 Analysis of Algorithms – study notes",
                "Study notes for the final topics of CMPE371 Analysis of Algorithms: every method as a picture, step by step, "
                "with solved class, slide and trial-exam questions. Read them in your browser.",
                "notes/style.css") + f"""<body>

<header class="top">
  <div class="wrap">
    <p class="course">{e(COURSE)}</p>
    <h1>Study notes: final topics</h1>
    <p>Few words, many pictures. Every method is shown step by step, then used in solved problems.
       Tap a topic to read it here.</p>
    <span class="tag">Unofficial student notes, not an official course page</span>
  </div>
</header>

<main class="wrap">

  <section aria-labelledby="topics">
    <h2 id="topics">Topics</h2>
    <div class="grid">
{cards}    </div>
  </section>
{extra_section}
  <section class="two">
    <div class="box">
      <h2>What the colours mean</h2>
      {legend(True, "        ").replace(chr(10) + "</ul>", chr(10) + "        <li>" + EXTRA_TAG + "not in the lecture notes</li>" + chr(10) + "      </ul>")}
    </div>
    <div class="box">
      <h2>Midterm topics</h2>
      <p>Everything before the master method:
         <a href="{url(MIDTERM_PDF)}">the tutorial notes (PDF)</a></p>
    </div>
  </section>

  <section aria-labelledby="exams">
    <h2 id="exams">Trial exam questions: where are they solved?</h2>
    <table class="exams">
{exam_rows(known)}    </table>
    <p class="note">The other questions (Trial Exam 1 Q1–Q3, Trial Exam 2 Q1 B and Q4, Trial Exam 3) are midterm topics.</p>
  </section>

</main>

<footer>
  <div class="wrap">
    <p>Unofficial study notes, written from the class boards, the notebook, the slides, the exercise decks and the trial exams.
       Everything with the label {EXTRA_TAG} is not in the lecture notes: it comes from the study book and textbook examples, or is an own example.
       Every number was computed again by a program.</p>
  </div>
</footer>

</body>
</html>
"""


def main(names):
    all_names = {d["name"] for d in DOCS}
    for n in names:
        if n not in all_names:
            sys.exit(f"unknown name {n!r}; use one of: {', '.join(sorted(all_names))}")
    OUT.mkdir(exist_ok=True)
    (OUT / "style.css").write_text(CSS, encoding="utf-8")
    pages, known = {}, set()
    for k, doc in enumerate(DOCS):
        slug = doc["slug"]
        pdf = pymupdf.open(ROOT / doc["pdf"])
        n = pdf.page_count
        strips = [strip(page) for page in pdf]
        have = sorted((OUT / "img" / slug).glob("p*.webp"))
        if not names or doc["name"] in names or len(have) != n:
            print(f"pictures: {slug} ({n} pages)")
            render(pdf, slug, strips)
        sizes = []
        for i in range(1, n + 1):
            with Image.open(OUT / "img" / slug / f"p{i:02d}.webp") as im:
                sizes.append(im.size)
        toc = contents(pdf, strips)
        known |= {t[4] for t in toc}
        prev_doc = DOCS[k - 1] if k > 0 else None
        next_doc = DOCS[k + 1] if k + 1 < len(DOCS) else None
        (OUT / f"{slug}.html").write_text(reader_html(doc, toc, sizes, prev_doc, next_doc), encoding="utf-8")
        pages[slug] = n
    (ROOT / "index.html").write_text(home_html(pages, render_cards(), known), encoding="utf-8")
    print(f"website: index.html and notes/ ({sum(pages.values())} pages)")


if __name__ == "__main__":
    main(sys.argv[1:])
