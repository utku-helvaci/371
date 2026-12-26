"""Pictures for topic 05: master method.  Orange = f(n) (the root), blue = the leaves, green = the winner."""
import math
from fractions import Fraction as Fr

import algos as al
import data as da
from figs import pic, steps
from gen_dp import W

OUT = {}


# ---------------------------------------------------------------------- printing powers
def ex(x):
    """exponent as printed"""
    return str(int(x)) if float(x).is_integer() else f"{x:.3f}".rstrip("0")


def powr(e, v="n"):
    return "1" if e == 0 else v if e == 1 else f"\\sqrt {v}" if e == .5 else f"{v}^{{{ex(e)}}}"


def lgs(k, v="n"):
    return "" if k == 0 else f"\\lg {v}" if k == 1 else f"\\lg^{k} {v}"


def fr(q):
    q = Fr(q)
    return str(q.numerator) if q.denominator == 1 else f"\\tfrac{{{q.numerator}}}{{{q.denominator}}}"


def logba(a, b):
    a, b = Fr(a), Fr(b)
    pa = lambda q: str(q.numerator) if q.denominator == 1 else f"({q.numerator}/{q.denominator})"
    base = str(b.numerator) if b.denominator == 1 else f"{b.numerator}/{b.denominator}"
    return f"\\log_{{{base}}}{pa(a)}"


def result(r, v="n"):
    """the answer in Theta form"""
    exact = float(2 * r["power"]).is_integer() or r["case"] == 3
    lead = powr(r["power"], v)
    if not exact:
        return f"\\Theta({v}^{{{logba(r['a'], r['b'])}}})=\\Theta({lead})"
    body = lead if r["logs"] == 0 else (("" if lead == "1" else lead + "\\,") + lgs(r["logs"], v))
    return f"\\Theta({body})"


# ---------------------------------------------------------------------- the line of powers
def line(r, f, width=6.9, v="n", leaf=None):
    """Stations 1, n, n^2 ... on a line. Blue arrow = power of the leaves, orange arrow = f. Purple = the gap."""
    e, p, k = r["e"], r["p"], r["k"]
    hi = max(2, math.ceil(max(e, p) + .2))
    u = width / hi
    xe, xp = e * u, p * u + .3 * k
    b = [W, f"\\draw[-{{Stealth[length=1.8mm]}},c-mute,line width=.8pt] (0,0)--({width + .45:.2f},0);\n"]
    if r["case"] != 2:
        b.append(f"\\draw[c-name,line width=2.6pt] ({xe:.2f},0)--({xp:.2f},0);\n")
    for t in range(hi + 1):
        b.append(f"\\node[draw=c-mute,fill=white,rounded corners=.8mm,line width=.6pt,inner sep=1.3pt,minimum height=4mm,font=\\scriptsize] at ({t * u:.2f},0){{$\\vphantom{{n^2}}{powr(t, v)}$}};\n")
    win = "draw=c-good,fill=c-goodbg,line width=.9pt,rounded corners=.8mm,inner sep=2pt"
    lose = "inner sep=2pt"
    lo, up = (win if r["case"] != 1 else lose), (win if r["case"] != 3 else lose)

    def clamp(x, w):                        # keep the label inside the picture
        return min(max(x, w - .3), width + .5 - w)

    leaf = leaf or (f"{v}^{{{logba(r['a'], r['b'])}}}" + (f"={powr(e, v)}"))
    b.append(f"\\draw[-{{Stealth[length=1.6mm]}},c-read,line width=1.1pt] ({xe:.2f},.62)--({xe:.2f},.23);\\node[font=\\footnotesize,{up},text=c-read] at ({clamp(xe, .95):.2f},.84){{${leaf}$}};\n")
    b.append(f"\\draw[-{{Stealth[length=1.6mm]}},c-now,line width=1.1pt] ({xp:.2f},-.62)--({xp:.2f},-.23);\\node[font=\\footnotesize,{lo},text=c-now!85!black] at ({clamp(xp, .75):.2f},-.84){{$f({v})={f}$}};\n")
    return pic("".join(b))


def nb(b, v="n"):
    b = Fr(b)
    return f"\\frac {v}{{{b.numerator}}}" if b.denominator == 1 else f"\\frac{{{b.denominator}{v}}}{{{b.numerator}}}"


def regular(r, f, v="n"):
    """a f(n/b) <= c f(n), written out"""
    x, p, k, a = nb(r["b"], v), r["p"], r["k"], Fr(r["a"])
    q = f"\\left({x}\\right)^{{{int(p)}}}" if p != 1 else x
    left = ("" if a == 1 else f"{fr(a)}\\cdot") + q + (f"\\lg {x}" if k else "")
    return f"{left}{'\\le' if k else '='}{fr(r['c'])}\\,{f}"


def lines(r, f, v="n"):
    """What you write in the exam."""
    e = powr(r["e"], v) if r["e"] not in (0,) else "1"
    out = [f"$a={fr(r['a'])},\\enspace b={fr(r['b'])},\\enspace f({v})={f}$",
           f"${v}^{{\\log_b a}}={v}^{{{logba(r['a'], r['b'])}}}={'n^0=' if r['e'] == 0 and v == 'n' else ''}{e}$"]
    gap = f"\\textcolor{{c-name}}{{{ex(r['gap'])}}}"
    E = "" if r["e"] == 0 else ex(r["e"])
    if r["case"] == 1:
        out.append(f"${f}=O({v}^{{{E}-\\varepsilon}})$,\\enspace $0<\\varepsilon<{gap}$:\\enspace\\textbf{{Case 1}}")
    elif r["case"] == 2:
        out.append((f"$f({v})=\\Theta({powr(r['e'], v)})$:\\enspace\\textbf{{Case 2}}, $k=0$" if r["k"] == 0 else
                    f"$f({v})=\\Theta({powr(r['e'], v)}\\,\\lg^{{{r['k']}}} {v})$:\\enspace\\textbf{{Case 2}}, $k={r['k']}$"))
    else:
        out.append(f"${f}=\\Omega({v}^{{{E}{'+' if E else ''}\\varepsilon}})$,\\enspace $0<\\varepsilon<{gap}$:\\enspace\\textbf{{Case 3}}")
        out.append(f"Check: ${regular(r, f, v)}$,\\enspace $c={fr(r['c'])}<1$ \\good{{\\checkmark}}")
    return out


def card(rec, width=6.9):
    tex, a, b, f, p, k, src = rec
    r = al.master(a, b, p, k)
    body = line(r, f, width) + "\\par\\vspace{1.2mm}\\begin{tabular}{@{}l@{}}" + "\\\\[.6mm]".join(lines(r, f)) + "\\end{tabular}"
    body += f"\\par\\vspace{{1.2mm}}\\tcbox[enhanced,on line,colback=c-goodbg,colframe=c-good,arc=1mm,boxrule=.7pt,left=1.2mm,right=1.2mm,top=.5mm,bottom=.5mm]{{$T(n)={result(r)}$}}"
    return f"$T(n)={tex}$\\hfill{{\\normalfont\\scriptsize\\color{{c-mute}}{src}}}", body


ALL = {rec[0]: rec for rec in da.MASTER}
CASE = {1: [], 2: [], 3: []}
for rec in da.MASTER:
    CASE[al.master(*rec[1:3], *rec[4:6])["case"]].append(rec)
SLIDE = da.MASTER[:3]
AUG = da.MASTER[-1]
EX5 = next(q for q in da.MASTER if q[6] == "Ex 5")
for c in (1, 2, 3):
    OUT[f"05_case{c}"] = steps(2, [card(q) for q in CASE[c] if q not in SLIDE and q not in (AUG, EX5)])


def howto():
    r = al.master(4, 2, 3)
    s = line(r, "n^3")
    s = s.replace("\\end{tikzpicture}", "\\node[w,anchor=west,text=c-read] at (4.35,.84){the leaves};\\node[w,anchor=east,text=c-now!85!black] at (4.05,-.84){the root};\\node[w,text=c-name] at (4.05,.3){gap};\n\\end{tikzpicture}")
    return ("How to read the pictures", s + "\\par\\vspace{1.5mm}\\begin{tabular}{@{}l@{}}The line shows the powers of $n$.\\\\[.6mm]\\rd{Blue} = leaves.\\enspace\\now{Orange} = $f(n)$, the root.\\\\[.6mm]\\textcolor{c-name}{\\textbf{Purple}} = the gap $\\varepsilon$.\\enspace\\good{Green box} = the winner.\\\\[1.4mm]"
            "The words below each picture are\\\\\\textbf{what you write in the exam}.\\end{tabular}")


OUT["05_slides"] = steps(2, [howto()] + [card(q) for q in SLIDE])
OUT["05_ex5_card"] = steps(1, [card(EX5)])
OUT["05_aug_line"] = line(al.master(*AUG[1:3], *AUG[4:6]), AUG[3], 8.2)
OUT["05_aug_result"] = f"$T(n)={result(al.master(*AUG[1:3], *AUG[4:6]))}$"


# ---------------------------------------------------------------------- the general tree
def gen_tree():
    b = [W]
    root = "circle,draw=c-now,fill=c-nowbg,line width=1.1pt,inner sep=1pt,font=\\footnotesize"
    mid = "circle,draw=c-mute,fill=c-soft,line width=.6pt,inner sep=.6pt,font=\\scriptsize"
    b.append(f"\\node[{root},minimum size=9mm](r) at (0,0){{$f(n)$}};\n")
    for i, x in enumerate((-2.4, 0, 2.4)):
        b.append(f"\\node[{mid},minimum size=8.4mm](m{i}) at ({x},-1.35){{$f(\\frac nb)$}};\\draw[ge] (r)--(m{i});\n")
        for j, dx in enumerate((-.75, 0, .75)):
            b.append(f"\\node[{mid},minimum size=4mm](s{i}{j}) at ({x + dx},-2.45){{}};\\draw[ge] (m{i})--(s{i}{j});\n")
            for q in (-.2, 0, .2):
                b.append(f"\\draw[gfade] (s{i}{j})--({x + dx + q},-3.0);\n")
    b.append("\\node[w,text=c-mute] at (0,-3.2){$\\vdots$};\n")
    for i in range(27):
        b.append(f"\\node[circle,draw=c-read,fill=c-readbg,line width=.6pt,inner sep=0pt,minimum size=2mm] at ({(i - 13) * .25:.2f},-3.75){{}};\n")
    b.append("\\draw[decorate,decoration={brace,amplitude=1.6mm},c-mute] (-3.75,-3.85)--(-3.75,.35) node[midway,left=2mm,w]{$\\log_b n$\\\\levels};\n")
    b.append("\\node[w,text=c-mute] at (1.95,-.42){$a$ children};\n")
    b.append("\\node[w,anchor=west,font=\\footnotesize\\bfseries,text=c-head] at (4.4,.75){cost of the level};\n")
    for y, t, col in ((0, "$f(n)$", "c-now!85!black"), (-1.35, "$a\\cdot f(\\frac nb)$", "c-ink"), (-2.45, "$a^2\\cdot f(\\frac n{b^2})$", "c-ink"),
                      (-3.75, "$a^{\\log_b n}=n^{\\log_b a}$ leaves", "c-read")):
        b.append(f"\\draw[c-line,dashed,line width=.5pt] (3.55,{y})--(4.3,{y});\\node[w,anchor=west,text={col}] at (4.4,{y}){{{t}}};\n")
    return pic("".join(b))


OUT["05_tree"] = gen_tree()


# ---------------------------------------------------------------------- three trees for n = 8
def tree8(cost, names, bw=1.75):
    """4 T(n/2) + f(n), n = 8: 1, 4, 16, 64 nodes; the bars show the cost of each level."""
    lv = [4 ** i * cost(8 // 2 ** i) for i in range(3)] + [64]
    top, b = max(lv), []
    ys = [0, -.72, -1.36, -1.95]
    b.append(f"\\node[circle,draw=c-now,fill=c-nowbg,line width=1pt,inner sep=0pt,minimum size=4mm](r) at (0,{ys[0]}){{}};\n")
    for i in range(4):
        x = (i - 1.5) * .62
        b.append(f"\\node[circle,draw=c-mute,fill=c-soft,line width=.6pt,inner sep=0pt,minimum size=2.7mm](m{i}) at ({x:.2f},{ys[1]}){{}};\\draw[gfade] (r)--(m{i});\n")
        for j in range(4):
            xx = x + (j - 1.5) * .15
            b.append(f"\\draw[gfade] (m{i})--({xx:.3f},{ys[2]});\\fill[c-mute] ({xx:.3f},{ys[2]}) circle (.045);\n")
            for q in range(4):
                b.append(f"\\fill[c-read] ({xx + (q - 1.5) * .0375:.3f},{ys[3] + .07}) rectangle ({xx + (q - 1.5) * .0375 + .019:.3f},{ys[3] - .07});\n")
    x0 = 1.5
    for i, (y, c) in enumerate(zip(ys, lv)):
        col = ("c-now", "c-nowbg") if i == 0 else ("c-read", "c-readbg") if i == 3 else ("c-mute", "c-soft")
        w = c / top * bw
        b.append(f"\\draw[draw={col[0]},fill={col[1]},line width=.7pt] ({x0},{y - .17:.2f}) rectangle ({x0 + w:.2f},{y + .17:.2f});\\node[font=\\scriptsize\\bfseries,anchor=west,inner sep=1.5pt] at ({x0 + w:.2f},{y}){{{c}}};\n")
    b.append(f"\\path ({x0 + bw + .55:.2f},0);\n")
    return pic("".join(b)), sum(lv), lv


three = [("n", lambda x: x, "Levels \\textbf{grow}. The \\rd{leaves} win.", "n^2", "number of leaves"), ("n^2", lambda x: x * x, "All levels are \\textbf{equal}. Count them: $\\lg n$.", "n^2\\lg n", ""),
         ("n^3", lambda x: x ** 3, "Levels \\textbf{shrink}. The \\now{root} wins.", "n^3", "")]
its = []
for f, fun, cap, ans, _ in three:
    p, tot, lv = tree8(fun, None)
    its.append((f"$4\\,T(n/2)+{f}$", p + f"\\capt{{{cap}\\\\$T(n)=\\Theta({ans})$}}"))
OUT["05_three"] = steps(3, its)


# ---------------------------------------------------------------------- the zones on the line
def zones(width=13.5):
    m = width / 2
    b = [W]
    b.append(f"\\fill[c-readbg!70] (0,-.32) rectangle ({m - .8},.32);\\fill[c-nowbg!80] ({m + 1.35},-.32) rectangle ({width},.32);\\fill[c-goodbg] ({m - .12},-.32) rectangle ({m + 1.0},.32);\n")
    b.append(f"\\fill[pattern=north east lines,pattern color=c-bad!55] ({m - .8},-.32) rectangle ({m - .12},.32);\\fill[pattern=north east lines,pattern color=c-bad!55] ({m + 1.0},-.32) rectangle ({m + 1.35},.32);\n")
    b.append(f"\\draw[-{{Stealth[length=2mm]}},c-ink,line width=.8pt] (-.1,0)--({width + .4},0);\n")
    b.append(f"\\draw[-{{Stealth[length=2mm]}},c-read,line width=1.4pt] ({m},1.0)--({m},.36);\\node[w,text=c-read] at ({m},1.25){{leaves: $n^{{\\log_b a}}$}};\n")
    l, r = (m - .8) / 2, m + 1.35 + (width - m - 1.35) / 2
    b.append(f"\\node[w] at ({l:.2f},.62){{\\textbf{{Case 1}}: $f$ is here}};\\node[w] at ({r:.2f},.62){{\\textbf{{Case 3}}: $f$ is here}};\\node[w] at ({m + .44:.2f},-.62){{\\textbf{{Case 2}}: $f$ is here}};\n")
    b.append(f"\\node[w,text=c-mute] at ({m + .44:.2f},-1.0){{the same, or times $\\lg^k n$}};\n")
    b.append(f"\\node[w,text=c-mute] at ({l:.2f},-.62){{smaller, by a power $n^{{\\varepsilon}}$}};\\node[w,text=c-mute] at ({r:.2f},-.62){{bigger, by a power $n^{{\\varepsilon}}$}};\n")
    return pic("".join(b))


OUT["05_zones"] = zones()


# ---------------------------------------------------------------------- regularity
def reg_pic():
    b, r = [W], al.master(4, 2, 3)
    assert r["c"] == Fr(1, 2)
    ws = (6.4, 3.2, 1.6)
    for i, (w, t) in enumerate(zip(ws, ("level 0:\\enspace $f(n)=n^3$", "level 1:\\enspace $4\\cdot(\\frac n2)^3=\\frac12\\,n^3$", "level 2:\\enspace $\\frac14\\,n^3$"))):
        y = -i * .62
        c = ("c-now", "c-nowbg") if i == 0 else ("c-mute", "c-soft")
        b.append(f"\\node[w,anchor=west] at (-3.7,{y:.2f}){{{t}}};\\draw[draw={c[0]},fill={c[1]},line width=.9pt] (0,{y - .22:.2f}) rectangle ({w},{y + .22:.2f});\n")
        if i:
            x0, x1 = ws[i - 1] - .15, w + .06
            b.append(f"\\draw[-{{Stealth[length=1.8mm]}},c-name,line width=1.1pt] ({x0:.2f},{y + .38:.2f}) to[out=-90,in=0] ({x1:.2f},{y:.2f});\n")
            b.append(f"\\node[w,anchor=west,text=c-name] at ({x0 + .12:.2f},{y + .08:.2f}){{$\\times\\frac12${',\\enspace so $c=\\frac12<1$ \\checkmark' if i == 1 else ''}}};\n")
    return pic("".join(b))


OUT["05_regular"] = reg_pic()


# ---------------------------------------------------------------------- case 2 with lg^k: stairs
def stairs():
    b = [W]
    N, u, h = 8, .56, .3
    for i in range(N):
        b.append(f"\\draw[draw=c-mute,fill=c-soft,line width=.6pt] (0,{-i * h:.2f}) rectangle ({N * u:.2f},{-(i + 1) * h:.2f});\n")
        w = (N - i) * u
        x0 = 8.3
        b.append(f"\\draw[draw=c-line,fill=white,line width=.4pt] ({x0},{-i * h:.2f}) rectangle ({x0 + N * u:.2f},{-(i + 1) * h:.2f});\\draw[draw=c-now,fill=c-nowbg,line width=.6pt] ({x0},{-i * h:.2f}) rectangle ({x0 + w:.2f},{-(i + 1) * h:.2f});\n")
    b.append(f"\\node[w] at ({N * u / 2:.2f},.35){{$2\\,T(n/2)+n$:\\enspace each level costs $n$}};\\node[w] at ({8.3 + N * u / 2:.2f},.35){{$2\\,T(n/2)+n\\lg n$:\\enspace $n\\lg n,\\;n(\\lg n-1),\\;\\ldots$}};\n")
    for x0 in (0, 8.3):
        b.append(f"\\draw[decorate,decoration={{brace,amplitude=1.4mm,mirror}},c-mute] ({x0 - .1},0)--({x0 - .1},{-N * h:.2f}) node[midway,left=1.6mm,w]{{$\\lg n$\\\\levels}};\n")
    b.append(f"\\node[w,text=c-good] at ({N * u / 2:.2f},{-N * h - .3:.2f}){{sum: $n\\lg n$}};\\node[w,text=c-good] at ({8.3 + N * u / 2:.2f},{-N * h - .3:.2f}){{sum: half of the square, $\\frac12\\,n\\lg^2 n$}};\n")
    return pic("".join(b))


OUT["05_stairs"] = stairs()


# ---------------------------------------------------------------------- square roots
def chain():
    b = [W]
    x = 0
    for i in range(5):
        v, m = 2 ** (16 >> i), 16 >> i
        if i:
            b.append(f"\\draw[-{{Stealth[length=1.8mm]}},c-mute,line width=.9pt] ({x - 1.55:.2f},0)--({x - .75:.2f},0) node[midway,above,w]{{$\\sqrt{{\\ }}$}};\\draw[-{{Stealth[length=1.8mm]}},c-now,line width=.9pt] ({x - 1.75:.2f},-.8)--({x - .45:.2f},-.8) node[midway,above,w,text=c-now]{{half}};\n")
        b.append(f"\\node[draw=c-read,fill=c-readbg,rounded corners=1mm,inner sep=3pt,font=\\small] at ({x:.2f},0){{{v if v < 1000 else '65\\,536'}}};\\node[draw=c-now,fill=c-nowbg,rounded corners=1mm,inner sep=3pt,font=\\small] at ({x:.2f},-.8){{$2^{{{m}}}$}};\n")
        x += 2.3
    b.append("\\node[w,anchor=east,text=c-mute] at (-.85,0){$n$};\\node[w,anchor=east,text=c-mute] at (-.55,-.8){$n=2^m$};\n")
    return pic("".join(b))


OUT["05_chain"] = chain()

its = []
for i, (tex, a, f, src) in enumerate(da.MASTER_ROOT):
    r = al.master(a, 2, 1)
    m = f.replace("2m", "2m")
    ans = {1: "\\Theta(\\lg^2 n)", 2: "\\Theta(\\lg n\\cdot\\lg\\lg n)", 3: "\\Theta(\\lg n)"}[r["case"]]
    q = "" if a == 1 else f"{a}\\,"
    ln = [f"$n=2^m,\\enspace m=\\lg n,\\enspace \\sqrt n=2^{{m/2}}$", f"$S(m)={q}S(m/2)+{f}$", f"$a={a},\\enspace b=2$:\\enspace $m^{{{logba(a, 2)}}}={powr(r['e'], 'm')}$"]
    if r["case"] == 1:
        ln.append(f"${f}=O(m^{{2-\\varepsilon}})$: \\textbf{{Case 1}}")
    elif r["case"] == 2:
        ln.append(f"${f}=\\Theta(m)$: \\textbf{{Case 2}}")
    else:
        ln.append(f"${f}=\\Omega(m^{{\\varepsilon}})$: \\textbf{{Case 3}},\\enspace $c=\\frac12$")
    ln.append(f"$S(m)={result(r, 'm')}$")
    its.append((f"$T(n)={tex}$", "\\begin{tabular}{@{}l@{}}" + "\\\\[1mm]".join(ln) + f"\\end{{tabular}}\\par\\vspace{{1.2mm}}\\tcbox[enhanced,on line,colback=c-goodbg,colframe=c-good,arc=1mm,boxrule=.7pt,left=1.2mm,right=1.2mm,top=.5mm,bottom=.5mm]{{$T(n)={ans}$}}\\par\\vspace{{.6mm}}{{\\scriptsize\\color{{c-mute}}{src}}}"))
OUT["05_root"] = steps(3, its)


# ---------------------------------------------------------------------- where it does not work
NO = [("64\\,T(n/8)\\bad{\\,-\\,n^2}", "$f(n)=-n^2$ is \\bad{negative}.", "Ex 9"), ("\\bad{2^n}\\,T(n/2)+n^n", "$a=2^n$ is \\bad{not a constant}: it changes with $n$.", "Ex 10"),
      ("\\bad{0.5}\\,T(n/3)+1/n", "$a=0.5$ is \\bad{less than 1}. (Half a subproblem?)", "Ex 11"), ("T(\\bad{3n/2})+n", "$b=\\frac23$ is \\bad{less than 1}: the problem gets \\bad{bigger}.", "Tutorial 5")]


def tmath(t):
    return t.replace("\\bad{", "\\textcolor{c-bad}{")


OUT["05_no"] = steps(2, [(f"$T(n)={tmath(a)}$\\hfill{{\\normalfont\\scriptsize\\color{{c-mute}}{s}}}", f"\\strut {b}") for a, b, s in NO])


def between():
    """n/lg n against n: smaller, but not by a power."""
    b, width = [W], 9.0
    b.append(f"\\draw[-{{Stealth[length=1.8mm]}},c-mute,line width=.8pt] (0,0)--({width},0);\n")
    x1, xf = 6.6, 5.75
    b.append("\\fill[c-readbg!80] (.3,-.16) rectangle (4.9,.16);\\fill[pattern=north east lines,pattern color=c-bad!60] (4.9,-.16) rectangle (6.4,.16);\n")
    b.append(f"\\draw[-{{Stealth[length=1.8mm]}},c-mute,line width=.8pt] (0,0)--({width},0);\n")
    b.append("\\node[w] at (2.6,.42){Case 1: $n^{0.9},\\;n^{0.99},\\;n^{0.999},\\ldots$};\n")
    b.append(f"\\node[draw=c-mute,fill=white,rounded corners=.8mm,line width=.6pt,inner sep=1.3pt,minimum height=4mm,font=\\scriptsize] at ({x1},0){{$n$}};\n")
    b.append(f"\\draw[-{{Stealth[length=1.6mm]}},c-read,line width=1.1pt] ({x1},.62)--({x1},.23);\\node[w,text=c-read] at ({x1 + .2},.84){{$n^{{\\log_2 2}}=n$}};\n")
    b.append(f"\\draw[-{{Stealth[length=1.6mm]}},c-now,line width=1.1pt] ({xf},-.62)--({xf},-.2);\\node[w,text=c-now!85!black] at ({xf},-.84){{$n/\\lg n$}};\n")
    return pic("".join(b))


OUT["05_between"] = between()


# ---------------------------------------------------------------------- Tutorial 5: from the tree to the answer
def tree_t5():
    b = [W]
    pos = {0: [(0, 0)], 1: [(-2.3, -1.05), (2.3, -1.05)], 2: [(-3.45, -2.1), (-1.15, -2.1), (1.15, -2.1), (3.45, -2.1)]}
    lab = ["$n^3$", "$(n/2)^3$", "$(n/4)^3$"]
    for d in (1, 2):
        for i, (x, y) in enumerate(pos[d]):
            px, py = pos[d - 1][i // 2]
            b.append(f"\\draw[ge] ({px},{py})--({x},{y});\n")
    for d in pos:
        for x, y in pos[d]:
            b.append(f"\\node[fill=white,draw={'c-now' if d == 0 else 'c-mute'},rounded corners=1mm,line width=.7pt,inner sep=2.5pt,font=\\footnotesize] at ({x},{y}){{{lab[d]}}};\n")
    b.append("\\node[w,text=c-mute] at (0,-2.75){$\\vdots$\\qquad$\\vdots$\\qquad$\\vdots$};\\node[w,text=c-read] at (0,-3.3){$\\Theta(1)\\quad\\Theta(1)\\quad\\cdots\\quad\\Theta(1)$};\n")
    b.append("\\draw[decorate,decoration={brace,amplitude=1.6mm},c-mute] (-4.6,-3.4)--(-4.6,.25) node[midway,left=2mm,w]{$\\lg n$\\\\levels};\n")
    b.append("\\node[w,anchor=west,font=\\footnotesize\\bfseries,text=c-head] at (5,.65){level cost};\n")
    for y, t in ((0, "$n^3$"), (-1.05, "$2\\cdot(\\frac n2)^3=\\frac14\\,n^3$"), (-2.1, "$4\\cdot(\\frac n4)^3=\\frac1{16}\\,n^3$"), (-2.75, "$\\vdots$")):
        b.append(f"\\draw[c-line,dashed,line width=.5pt] (4.2,{y})--(4.9,{y});\\node[w,anchor=west] at (5,{y}){{{t}}};\n")
    return pic("".join(b))


OUT["05_tree_t5"] = tree_t5()


# ---------------------------------------------------------------------- everything on one page
rows = []
for tex, a, b_, f, p, k, src in da.MASTER:
    r = al.master(a, b_, p, k)
    rows.append((r["case"], f"${tex}$ & ${powr(r['e'])}$ & ${f}$ & {r['case']} & ${result(r).split('=')[-1]}$ & \\muted{{{src}}}\\\\\n"))
OUT["05_table"] = ("{\\footnotesize\\renewcommand{\\arraystretch}{1.28}\\begin{tabular}{@{}l@{\\hspace{8mm}}l@{\\hspace{8mm}}l@{\\hspace{8mm}}c@{\\hspace{8mm}}l@{\\hspace{8mm}}l@{}}\\toprule\n"
                   "\\textbf{$T(n)$} & \\rd{leaves} $n^{\\log_b a}$ & \\now{$f(n)$} & \\textbf{case} & \\textbf{answer} & from\\\\\\midrule\n"
                   + "".join(t for _, t in rows) + "\\bottomrule\\end{tabular}}")

if __name__ == "__main__":
    print(len(OUT), "figures;", {c: len(v) for c, v in CASE.items()})
