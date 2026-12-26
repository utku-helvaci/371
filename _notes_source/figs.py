"""Small drawing helpers. Every function returns TikZ code as a string.

Colours always mean the same thing (see cmpe371.sty):
orange = what we do now, blue = older values we read, green = taken, red = rejected.
"""
import re


def name(v):
    """Vertex name as it is printed: v1 becomes v with a small 1."""
    m = re.fullmatch(r"([A-Za-z])(\d+)", str(v))
    return f"${m[1]}_{{{m[2]}}}$" if m else str(v)


def num(x):
    if x is None:
        return ""
    if x == float("inf"):
        return r"$\infty$"
    s = f"{x:g}" if isinstance(x, float) else str(x)
    return "\\textminus{}" + s[1:] if s.startswith("-") else s


def pic(body, opts=""):
    return "\\begin{tikzpicture}[" + opts + "]\n" + body + "\\end{tikzpicture}"


# ---------------------------------------------------------------------- graphs
def places(g):
    """Default place of the small label of a vertex: above in the upper half, below in the lower half."""
    ys = [y for _, y in g["pos"].values()]
    mid = (max(ys) + min(ys)) / 2
    p = {v: ("above" if y > mid else "below") for v, (_, y) in g["pos"].items()}
    p.update(g.get("lab", {}))
    return p


def graph(g, scale=0.85, v=None, e=None, lab=None, weights=False, vdef="gW", edef=None, hide_edges=(), ring=(),
          under="", over="", size=None, wsty=None, only=None, ring_gap=1.15):
    """v = {vertex: style}, e = {(a,b): style}, lab = {vertex: small text next to it}, ring_gap = its distance (mm) at a vertex with a ring."""
    keep = lab is not None                 # keep room for labels, so the graph stands at the same place in every panel
    v, e, lab, wsty = v or {}, e or {}, lab or {}, wsty or {}
    edef = edef or ("gd" if g["directed"] else "ge")
    place = places(g)
    out = [under]
    sz = f",minimum size={size}mm" if size else ""
    for a, (x, y) in g["pos"].items():
        if only and a not in only:
            continue
        out.append(f"\\node[{v.get(a, vdef)}{sz}](n{a}) at ({x * scale:.3f},{y * scale:.3f}){{{name(a)}}};\n")
    if keep and not only:
        xs, ys = [q[0] * scale for q in g["pos"].values()], [q[1] * scale for q in g["pos"].values()]
        out.append(f"\\path ({min(xs) - .33:.2f},{min(ys) - .68:.2f}) ({max(xs) + .33:.2f},{max(ys) + .68:.2f});\n")
    if "box" in g:
        x0, y0, x1, y1 = (q * scale for q in g["box"])
        out.append(f"\\path ({x0:.2f},{y0:.2f}) rectangle ({x1:.2f},{y1:.2f});\n")
    for a in ring:
        out.append(f"\\node[ring] at (n{a}){{}};\n")
    for a, b, w in g["edges"]:
        if (a, b) in hide_edges or (only and (a not in only or b not in only)):
            continue
        sty = e.get((a, b)) or (None if g["directed"] else e.get((b, a))) or edef
        lbl = ""
        if weights and w is not None:
            pos = g.get("wpos", {}).get((a, b), 0.5)
            side = g.get("wside", {}).get((a, b)) or g.get("wside", {}).get((b, a))      # number beside a short edge, so its colour stays visible
            lbl = f"node[gw,pos={pos}{',anchor=' + side if side else ''}{',' + wsty[(a, b)] if (a, b) in wsty else ''}]{{{num(w)}}}"
        bend = g["bends"].get((a, b))
        if a == b:
            path = f"(n{a}) to[out=40,in=-40,looseness=6] {lbl} (n{b})"
        elif bend is None:
            path = f"(n{a}) -- {lbl} (n{b})"
        elif isinstance(bend, str):            # free curve, given as TikZ options
            path, sty = f"(n{a}) to[{bend}] {lbl} (n{b})", sty + ",overlay"      # its frame is given by g["box"]
        else:
            path = f"(n{a}) to[bend left={bend}] {lbl} (n{b})"
        out.append(f"\\draw[{sty}] {path};\n")
    for a, t in lab.items():
        if t in ("", None) or (only and a not in only):
            continue
        p = place[a]
        out.append(f"\\node[gl,{p}={ring_gap if a in ring else 1.15}mm of n{a}]{{{t}}};\n")
    out.append(over)
    return pic("".join(out))


def row(label, items, new=(), out=None, empty="empty", top=None, w=0.44, note=None):
    """A row of small boxes: a queue (out on the left, in on the right) or a stack (top on the right)."""
    b = [f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-mute] at (-0.08,0){{{label}}};\n"]
    x = 0.0
    if out is not None:
        b.append(f"\\node[draw=c-ink,fill=c-ink,text=white,font=\\bfseries\\footnotesize,minimum size=4mm,inner sep=0pt] at ({x + w / 2:.2f},0){{{name(out)}}};\n")
        b.append(f"\\draw[-{{Stealth[length=1.4mm]}},c-mute] ({x + w + .24:.2f},0)--({x + w + .02:.2f},0);\n")
        x += w + 0.27
    if not items:
        b.append(f"\\node[anchor=west,font=\\footnotesize\\itshape,text=c-mute,inner sep=1pt] at ({x:.2f},0){{{empty}}};\n")
    for i, q in enumerate(items):
        sty = "draw=c-now,line width=1.1pt,fill=c-nowbg" if q in new or (top is not None and i == len(items) - 1) else "draw=c-mute,fill=c-gray!55"
        b.append(f"\\node[{sty},font=\\bfseries\\footnotesize,minimum size=4mm,inner sep=0pt] at ({x + w / 2:.2f},0){{{name(q)}}};\n")
        x += w
    if note:
        b.append(f"\\node[anchor=west,font=\\scriptsize,text=c-mute] at ({x + .03:.2f},0){{{note}}};\n")
    return pic("".join(b), "baseline=-0.6mm")


# ---------------------------------------------------------------------- tables
class Grid:
    """A table drawn cell by cell, so single cells can be coloured and joined by arrows."""

    def __init__(self, cw=0.8, ch=0.5, font="\\footnotesize"):
        self.cw, self.ch, self.font, self.b, self.after = cw, ch, font, [], []

    def xy(self, r, c, dx=0.0, dy=0.0):
        return f"({(c + dx) * self.cw:.3f},{-(r + dy) * self.ch:.3f})"

    def cell(self, r, c, text="", fill=None, color=None, bold=False, line="c-line", lw=0.5, w=1):
        f = f"fill={fill}," if fill else ""
        self.b.append(f"\\draw[{f}draw={line},line width={lw}pt] ({(c - .5) * self.cw:.3f},{-(r - .5) * self.ch:.3f}) rectangle "
                      f"({(c - .5 + w) * self.cw:.3f},{-(r + .5) * self.ch:.3f});\n")
        self.text(r, c + (w - 1) / 2, text, color, bold)

    def frame(self, r, c, color="c-now", lw=1.6, h=1, w=1):
        self.after.append(f"\\draw[draw={color},line width={lw}pt,rounded corners=.3mm] ({(c - .5) * self.cw:.3f},{-(r - .5) * self.ch:.3f}) rectangle "
                          f"({(c - .5 + w) * self.cw:.3f},{-(r - .5 + h) * self.ch:.3f});\n")

    def text(self, r, c, text, color=None, bold=False, font=None, anchor=None):
        if text == "" or text is None:
            return
        if font is None and re.fullmatch(r"\d{5,}", str(text)):          # five digits must not touch the borders
            font = "\\fontsize{7}{8}\\selectfont" if "script" in self.font else "\\fontsize{8.3}{9}\\selectfont"
        o = f"font={font or self.font}{chr(92) + 'bfseries' if bold else ''},inner sep=0pt"
        o += f",text={color}" if color else ""
        o += f",anchor={anchor}" if anchor else ""
        self.after.append(f"\\node[{o}] at {self.xy(r, c)}{{{text}}};\n")

    def arrow(self, a, b, color="c-now", lw=1.0, bend=0, dash=False, shrink=1.2):
        o = f"draw={color},line width={lw}pt,-{{Stealth[length=1.7mm,width=1.5mm]}},shorten <={shrink}mm,shorten >={shrink}mm"
        o += ",dashed" if dash else ""
        self.after.append(f"\\draw[{o}] {self.xy(*a)} to[bend left={bend}] {self.xy(*b)};\n")

    def raw(self, s):
        self.after.append(s)

    def tex(self, opts=""):
        return pic("".join(self.b) + "".join(self.after), opts)


def tri(mc, upto=None, now=None, pairs=False, which="M", cw=0.86, ch=0.5, path=(), hide=(), font="\\footnotesize"):
    """Upper-triangle table M or S of the matrix chain. upto = set of finished cells, now = the cell we compute."""
    n, g = mc["n"], Grid(cw, ch, font)
    g.text(0, 0, f"${which}$", "c-head", True)
    for j in range(1, n + 1):
        g.text(0, j, str(j), "c-mute", True)
        g.text(j, 0, str(j), "c-mute", True)
    pair = {}
    if now and pairs:
        for idx, c in enumerate(mc["cand"][now]):
            pair[now[0], c["k"]] = pair[c["k"] + 1, now[1]] = f"k{idx + 1}"
    for i in range(1, n + 1):
        for j in range(i, n + 1):
            fill, txt, bold, col = None, "", False, None
            if (i, j) in pair:
                g.cell(i, j, "0" if i == j else str(mc["M"][i, j]), pair[i, j], None, True)
                continue
            if i == j:
                txt = "0" if which == "M" else "--"
                fill = "c-soft"
            elif upto is None or (i, j) in upto:
                txt = str(mc[which][i, j])
            if (i, j) in hide:
                txt, bold, col = hide[(i, j)], True, "c-bad"
            if now == (i, j):
                fill, bold, col = "c-nowbg", True, "c-now!75!black"
                txt = str(mc[which][i, j])
            if (i, j) in path:
                fill, bold = "c-goodbg", True
            g.cell(i, j, txt, fill, col, bold)
    if now:
        g.frame(now[0], now[1])
    return g.tex()


def steps(cols, items):
    """items = [(title, body)] or [(title, body, options)]; the option "raster multicolumn=2" makes a panel two columns wide"""
    return f"\\begin{{steps}}{{{cols}}}\n" + "".join(f"\\step{'[' + o[0] + ']' if o else ''}{{{t}}}{{{b}}}\n" for t, b, *o in items) + "\\end{steps}\n"
