"""Pictures for topic 06: brute force.  Orange = now, green = fits / finished, red = does not fit."""
import math

import algos as al
import data as da
import figs as fg
from figs import pic, steps
from gen_dp import W

OUT = {}


def big(x):
    """1307674368000 -> 1.3 x 10^12"""
    e = int(math.floor(math.log10(x)))
    return f"{x:,}".replace(",", "\\,") if x < 10 ** 8 else f"{x / 10 ** e:.1f}\\cdot10^{{{e}}}"


# ---------------------------------------------------------------------- four ways to attack a problem
def box(x, y, w, h, c="c-mute", f="c-soft", lw=.7):
    return f"\\draw[draw={c},fill={f},line width={lw}pt,rounded corners=.6mm] ({x:.2f},{y:.2f}) rectangle ({x + w:.2f},{y + h:.2f});\n"


def ways():
    dc = box(.95, 1.1, 1.9, .5) + "".join(box(x, .25, .85, .45, "c-read", "c-readbg") + f"\\draw[gfade] (1.9,1.1)--({x + .42:.2f},.7);\n" for x in (.4, 1.47, 2.54))
    bf = "".join(f"\\node[circle,draw={'c-good' if (i, j) == (2, 1) else 'c-bad!70'},fill={'c-goodbg' if (i, j) == (2, 1) else 'c-badbg'},line width=.8pt,inner sep=0pt,minimum size=4.2mm,font=\\scriptsize,text={'c-good' if (i, j) == (2, 1) else 'c-bad'}] at ({.45 + i * .72:.2f},{1.45 - j * .58:.2f}){{{'$\\checkmark$' if (i, j) == (2, 1) else '$\\times$'}}};\n"
                 for i in range(5) for j in range(3))
    dp = "".join(box(.25 + i * .56, .75, .56, .5, "c-read" if i < 5 else "c-now", "c-readbg" if i < 5 else "c-nowbg") for i in range(6))
    dp += "\\draw[-{Stealth[length=1.5mm]},c-read,line width=.9pt] (2.21,1.28) to[bend left=45] (3.28,1.3);\\draw[-{Stealth[length=1.5mm]},c-read,line width=.9pt] (2.77,.72) to[bend right=45] (3.34,.72);\n"
    gr = "".join(f"\\coordinate (q{i}) at ({x},{y});\n" for i, (x, y) in enumerate(((.3, .9), (1.4, 1.45), (1.4, .35), (2.5, 1.45), (2.5, .75), (3.55, 1.1))))
    gr += "\\draw[gfade] (q0)--(q2) (q1)--(q4) (q2)--(q4);\\draw[gtree] (q0)--(q1)--(q3)--(q5);\n" + "".join(f"\\fill[{'c-good' if i in (0, 1, 3, 5) else 'c-gray'}] (q{i}) circle (.1);\n" for i in range(6))
    frame = "\\path (0,0) rectangle (3.85,1.75);\n"
    return steps(4, [("Divide and conquer", pic(frame + dc) + "\\capt{\\textbf{Independent} parts.\\\\Solve each one.\\\\Topics 4, 5}"),
                     ("Brute force", pic(frame + bf) + "\\capt{Try \\textbf{everything}, keep the best.\\\\\\now{This topic}}"),
                     ("Dynamic programming", pic(frame + dp) + "\\capt{Parts \\textbf{depend} on each\\\\other: save the results.\\\\Topics 7--11}"),
                     ("Greedy", pic(frame + gr) + "\\capt{Take the best \\textbf{now},\\\\never look back.\\\\Topics 12, 15}")])


OUT["06_ways"] = ways()


# ---------------------------------------------------------------------- selection sort
def arr(A, done, now=None, read=(), swap=None, y=0.0, w=.72):
    b = []
    for i, v in enumerate(A):
        st = "draw=c-now,fill=c-nowbg,line width=1.4pt" if i == now else "draw=c-good,fill=c-goodbg,line width=1pt" if i < done else "draw=c-read,fill=c-readbg,line width=.7pt" if i in read else "draw=c-mute,fill=white,line width=.7pt"
        b.append(f"\\node[{st},font=\\bfseries\\small,minimum width={w * 10 - .8:.1f}mm,minimum height=6mm,inner sep=0pt] at ({i * w:.2f},{y:.2f}){{{v}}};\n")
    if swap and swap[0] != swap[1]:
        b.append(f"\\draw[{{Stealth[length=1.6mm]}}-{{Stealth[length=1.6mm]}},c-now,line width=1.1pt] ({swap[0] * w:.2f},{y + .34:.2f}) to[bend left=38] ({swap[1] * w:.2f},{y + .34:.2f});\n")
    return "".join(b)


def sort_steps(A):
    r, its = al.selection_sort(A), []
    n = len(A)
    for s in r["steps"]:
        i, m = s["i"], s["min"]
        p = pic(f"\\path (-.4,-1.45) rectangle ({(n - 1) * .72 + .4:.2f},.85);\n" + arr(s["before"], i, m, range(i, n), (i, m)) + arr(s["after"], i + 1, y=-1.1)
                + f"\\draw[-{{Stealth[length=1.5mm]}},c-mute,line width=.8pt] ({(n - 1) * .36:.2f},-.4)--({(n - 1) * .36:.2f},-.74);\n")
        smallest = s["before"][m]
        act = f"{smallest} is already in its place." if i == m else f"Swap {s['before'][i]} and {smallest}."
        c = s["comparisons"]
        its.append((f"Pass $i={i + 1}$: smallest of {', '.join(str(x) for x in s['before'][i:])}", p + f"\\capt{{Smallest: \\now{{{smallest}}}. {act}\\\\{c} comparison{'s' if c > 1 else ''}}}"))
    return steps(len(its), its)


OUT["06_sort_steps"] = sort_steps(da.SORT_1)
OUT["06_sort_answer"] = "$" + ",\\;".join(map(str, al.selection_sort(da.SORT_1)["sorted"])) + "$"
OUT["06_sort_count"] = "$" + "+".join(str(s["comparisons"]) for s in al.selection_sort(da.SORT_1)["steps"]) + f"={al.selection_sort(da.SORT_1)['comparisons']}$"


def triangle(n=8, u=.36):
    """dot = one comparison: pass i needs n-i of them"""
    b = [W]
    for i in range(1, n):
        b.append(f"\\node[w,anchor=east,text=c-mute] at (-.25,{-(i - 1) * u:.2f}){{$i={i}$}};\n")
        for j in range(n):
            on = j < n - i
            b.append(f"\\{'fill[c-now]' if on else 'draw[c-line]'} ({j * u:.2f},{-(i - 1) * u:.2f}) circle (.09);\n")
        b.append(f"\\node[w,anchor=west] at ({n * u:.2f},{-(i - 1) * u:.2f}){{{n - i}}};\n")
    return pic("".join(b))


OUT["06_triangle"] = triangle()
assert sum(8 - i for i in range(1, 8)) == 28


# ---------------------------------------------------------------------- string matching
def match(T, P, shifts=None, cw=.43, ch=.4, tail=None, names=True):
    """Every row = the pattern at one position. Green fits, red does not, white was not compared."""
    r = al.string_match(T, P)
    b = [W, "\\tikzset{q/.style={font=\\scriptsize\\bfseries,inner sep=0pt,text height=1.25ex,text depth=.1ex}}\n"]
    b.append(f"\\node[w,anchor=east,text=c-head] at (-.3,0){{\\textbf{{text}}}};\n")
    at = r["at"]
    for i, c in enumerate(T):
        hit = at <= i < at + len(P)
        b.append(f"\\draw[draw=c-mute,fill={'c-goodbg' if hit else 'c-soft'},line width=.5pt] ({(i - .5) * cw:.3f},{-ch / 2:.2f}) rectangle ({(i + .5) * cw:.3f},{ch / 2:.2f});\\node[q] at ({i * cw:.3f},0){{{c if c != ' ' else ''}}};\n")
    y, last, total = -.62, None, 0
    for row in r["rows"]:
        s = row["shift"]
        total += row["comparisons"]
        if shifts is not None and s not in shifts:
            continue
        if last is not None and s != last + 1:
            b.append(f"\\node[w,text=c-mute] at ({(last + s) / 2 * cw + .4:.2f},{y + .02:.2f}){{\\ldots\\ {tail or 'first letter does not fit'}\\ \\ldots}};\n")
            y -= ch
        for j, c in enumerate(P):
            st = "draw=c-good,fill=c-goodbg" if j < row["match"] else "draw=c-bad,fill=c-badbg" if j == row["match"] else "draw=c-line,fill=white,text=c-gray"
            col = "c-good!60!black" if j < row["match"] else "c-bad" if j == row["match"] else "c-gray"
            b.append(f"\\draw[{st},line width=.6pt] ({(s + j - .5) * cw:.3f},{y - ch / 2 + .02:.2f}) rectangle ({(s + j + .5) * cw:.3f},{y + ch / 2 - .02:.2f});\\node[q,text={col}] at ({(s + j) * cw:.3f},{y:.2f}){{{c}}};\n")
        if names:
            b.append(f"\\node[w,anchor=east,text=c-mute,font=\\scriptsize] at (-.3,{y:.2f}){{$i={s}$}};\n")
        b.append(f"\\node[w,anchor=west,text=c-mute,font=\\scriptsize] at ({(s + len(P)) * cw - .1:.2f},{y:.2f}){{{row['comparisons']}}};\n")
        last = s
        y -= ch
    return pic("".join(b)), r


p, r1 = match(*da.STR_1)
OUT["06_str1"] = p
OUT["06_str1_answer"] = f"found at $i={r1['at']}$ after {r1['comparisons']} comparisons"
T2, P2 = da.STR_2
good = [q["shift"] for q in al.string_match(T2, P2)["rows"] if q["match"] > 0]
p, r2 = match(T2, P2, [0, 1] + good, cw=.335, ch=.38)
OUT["06_str2"] = p
OUT["06_str2_answer"] = f"found at $i={r2['at']}$ after {r2['comparisons']} comparisons"
p, rw = match(*da.STR_W, cw=.5, ch=.42)
OUT["06_strw"] = p
OUT["06_strw_count"] = f"$7\\cdot4={rw['comparisons']}$"
assert (len(rw["rows"]), len(da.STR_W[1]), rw["comparisons"]) == (7, 4, 28)


# ---------------------------------------------------------------------- polynomial
def poly():
    c, x = da.POLY
    n = len(c) - 1

    def rowx(i, y, reuse):
        b, x0 = [], 0
        if reuse:
            b.append(f"\\node[draw=c-read,fill=c-readbg,rounded corners=.6mm,inner sep=2.2pt,font=\\footnotesize] at (.35,{y}){{{x ** (i - 1) if i else ''}}};\n" if i else "")
            if i:
                b.append(f"\\node[w,anchor=west] at (.75,{y}){{$\\cdot\\,\\now{{$2$}}={x ** i}$}};\n")
        else:
            t = "\\cdot".join(["\\now{$2$}"] * i) if i else "1"
            b.append(f"\\node[w,anchor=west] at (0,{y}){{${t}{'=' + str(x ** i) if i > 1 else ''}$}};\n")
        return "".join(b)

    out = []
    for reuse in (False, True):
        b = [W]
        order = range(n + 1) if reuse else range(n, -1, -1)
        for q, i in enumerate(order):
            y = -q * .55
            b.append(f"\\node[w,anchor=east,text=c-mute] at (-.25,{y}){{$2^{i}$:}};\n" + rowx(i, y, reuse))
            if reuse and i == 0:
                b.append(f"\\node[w,anchor=west] at (0,{y}){{$1$}};\n")
            k = (1 if i else 0) if reuse else i
            b.append(f"\\node[w,anchor=west,text=c-mute] at (2.75,{y}){{{k} mult.}};\n")
        out.append(pic("".join(b)))
    return out


a, b_ = poly()
OUT["06_poly_slow"], OUT["06_poly_fast"] = a, b_
c, x = da.POLY
OUT["06_poly_sum"] = "$" + "+".join(f"{c[i]}\\cdot{x ** i}" for i in range(len(c) - 1, -1, -1)) + f"={sum(q * x ** i for i, q in enumerate(c))}$"


# ---------------------------------------------------------------------- travelling salesman
CITY = {"1": (0, 2.5), "2": (3.1, 2.5), "3": (-.3, .9), "4": (1.6, 1.45), "5": (1.7, 0), "6": (3.8, .85)}
K6 = [(a, b) for a in CITY for b in CITY if a < b]


LAB = {"23": .27, "51": .74, "42": .55, "61": .62}


def city_pic(tour):
    b = [W, "\\path (-1.2,-.4) rectangle (4.5,3.6);\n"]
    bend = {("1", "6"): "out=60,in=65,looseness=1.45", ("1", "5"): "out=200,in=200,looseness=1.75", ("3", "6"): "out=8,in=172,looseness=.7"}
    for v, (x, y) in CITY.items():
        b.append(f"\\coordinate (c{v}) at ({x},{y});\n")
    used = set(zip(tour, tour[1:]))
    for a, c in K6:
        if (a, c) in used or (c, a) in used:
            continue
        b.append(f"\\draw[gfade] (c{a}) to[{bend.get((a, c), 'bend left=0')}] (c{c});\n")
    for a, c in zip(tour, tour[1:]):
        k = (a, c) if a < c else (c, a)
        o = bend.get(k, "bend left=0")
        if a > c and k in bend:                       # run through the curve backwards
            i, u = o.split(",")[0].split("=")[1], o.split(",")[1].split("=")[1]
            o = f"out={u},in={i}," + o.split(",")[2]
        b.append(f"\\draw[gdnow,shorten >=2.6mm,shorten <=2.6mm] (c{a}) to[{o}] node[pos={LAB.get(a + c, .5)},gw,text=c-now!80!black,fill=white]{{$d_{{{a}{c}}}$}} (c{c});\n")
    for v in CITY:
        b.append(f"\\node[{'gT' if v == tour[0] else 'gW'}] at (c{v}){{{v}}};\n")
    return pic("".join(b))


t1, t2 = "1234561", "5134265"
OUT["06_tsp6"] = steps(2, [(f"Tour 1: {'--'.join(t1)}", city_pic(t1) + "\\capt{Length $=" + "+".join(f"d_{{{a}{c}}}" for a, c in zip(t1, t1[1:])) + "$}"),
                           (f"Tour 2: {'--'.join(t2)}", city_pic(t2) + "\\capt{Length $=" + "+".join(f"d_{{{a}{c}}}" for a, c in zip(t2, t2[1:])) + "$}")])


def tsp4():
    pos = {1: (0, 1.9), 2: (2.5, 1.9), 3: (2.5, 0), 4: (0, 0)}
    d = da.TSP_4
    al_ = al.tours(d, 4)
    best = min(q["length"] for q in al_)
    base = lambda sty: "".join(f"\\node[gW,minimum size=5mm](t{v}) at ({x},{y}){{{v}}};\n" for v, (x, y) in pos.items()) + "".join(
        f"\\draw[{sty(a, c)}] (t{a})--(t{c}) node[gw,pos={.5 if {a, c} not in ({1, 3}, {2, 4}) else .3}]{{{w}}};\n" for (a, c), w in d.items())
    pics = [("The distances", pic(base(lambda a, c: "ge")) + "\\capt{all $d_{ij}$}")]
    seen = set()
    for q in al_:
        t = q["tour"]
        if t[::-1] in seen:
            continue
        seen.add(t)
        used = {frozenset(z) for z in zip(t, t[1:])}
        win = q["length"] == best
        s = pic(base(lambda a, c: ("gtree" if win else "gnow") if frozenset((a, c)) in used else "gfade"))
        if win:
            OUT["06_card"] = s                         # picture on the home page of the website
        total = "+".join(map(str, q["parts"])) + f"={q['length']}"
        pics.append(("--".join(map(str, t)), s + f"\\capt{{${total}$" + (" \\good{best}" if win else "") + "}"))
    return steps(4, pics)


OUT["06_tsp4"] = tsp4()


def growth():
    """length of the bar = number of digits of N!"""
    yr = 365.25 * 86400
    rows = []
    for N in (5, 10, 15, 20, 100):
        f = math.factorial(N)
        t = f * 1e-6
        if t < 1:
            s = f"{t * 1000:.2f} ms"
        elif t < 3600:
            s = f"{t:.1f} seconds"
        elif t < yr:
            s = f"{t / 86400:.0f} days"
        elif t < 1e6 * yr:
            s = f"{round(t / yr, -3):,.0f} years".replace(",", "\\,")
        else:
            e = int(math.log10(t / yr))
            s = f"$3\\cdot10^{{{e}}}$ years"
            assert round(t / yr / 10 ** e) == 3
        rows.append((N, f, s, len(str(f))))
    b = [W]
    b.append("\\node[w,anchor=east,font=\\footnotesize\\bfseries,text=c-head] at (0,.6){cities $N$};\\node[w,anchor=west,font=\\footnotesize\\bfseries,text=c-head] at (.5,.6){orders $N!$};\\node[w,anchor=west,font=\\footnotesize\\bfseries,text=c-head] at (3.0,.6){time at 1 $\\mu$s each};\\node[w,anchor=west,font=\\footnotesize\\bfseries,text=c-head] at (6.2,.6){number of digits of $N!$};\n")
    for i, (N, f, s, dg) in enumerate(rows):
        y = -i * .5
        big_ = f"{f:,}".replace(",", "\\,") if N <= 10 else f"{f / 10 ** (dg - 1):.1f}\\cdot10^{{{dg - 1}}}"
        w = dg * .058
        b.append(f"\\node[w,anchor=east] at (0,{y}){{\\textbf{{{N}}}}};\\node[w,anchor=west] at (.5,{y}){{${big_}$}};\\node[w,anchor=west] at (3.0,{y}){{{s}}};\\draw[draw=c-bad,fill=c-badbg,line width=.6pt] (6.2,{y - .14:.2f}) rectangle ({6.2 + w:.2f},{y + .14:.2f});\\node[w,anchor=west,text=c-mute] at ({6.25 + w:.2f},{y}){{{dg}}};\n")
    return pic("".join(b))


OUT["06_growth"] = growth()


# ---------------------------------------------------------------------- the later problems
def later(n=20):
    cat = math.comb(2 * n - 2, n - 1) // n
    chain = (n ** 3 - n) // 6
    rows = [("Coin row (topic 7)", "subsets of the coins", "2^n", 2 ** n, "n", n), ("Matrix chain (topic 8)", "ways to put brackets", "\\text{Catalan}", cat, "\\approx n^3/6", chain),
            ("LCS (topic 9)", "all pairs of subsequences", "2^m\\cdot2^n", 2 ** (2 * n), "m\\cdot n", n * n), ("0/1 knapsack (topic 10)", "subsets of the items", "2^n", 2 ** n, "n\\cdot C", n * 50),
            ("Rod cutting (topic 11)", "ways to cut", "2^{L-1}", 2 ** (n - 1), "\\approx L^2/2", n * (n + 1) // 2)]
    body = "".join(f"{a} & {b} & ${c}$ & \\bad{{${big(d)}$}} & ${e}$ & \\good{{${f:,}$}}\\\\\n".replace(",", "\\,") if False else
                   f"{a} & {b} & ${c}$ & \\bad{{${big(d)}$}} & ${e}$ & \\good{{${str(f) if f < 1000 else f'{f // 1000}' + chr(92) + ',' + f'{f % 1000:03d}'}$}}\\\\\n" for a, b, c, d, e, f in rows)
    body += f"TSP & orders of the cities & $N!$ & \\bad{{${big(math.factorial(n))}$}} & \\multicolumn{{2}}{{l}}{{no fast exact way is known}}\\\\\n"
    return ("{\\footnotesize\\renewcommand{\\arraystretch}{1.3}\\begin{tabular}{@{}l@{\\hspace{4mm}}l@{\\hspace{4mm}}l@{\\hspace{3mm}}l@{\\hspace{6mm}}l@{\\hspace{3mm}}l@{}}\\toprule\n"
            "\\textbf{Problem} & \\textbf{brute force tries} & \\multicolumn{2}{l}{\\textbf{how many, for size 20}} & \\multicolumn{2}{l}{\\textbf{dynamic programming}}\\\\\\midrule\n" + body + "\\bottomrule\\end{tabular}}")


OUT["06_later"] = later()

if __name__ == "__main__":
    print(len(OUT), "figures")
    for k in ("06_str1_answer", "06_str2_answer", "06_strw_count", "06_poly_sum", "06_sort_count"):
        print(k, OUT[k])
