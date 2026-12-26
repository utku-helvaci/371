"""Step pictures for topic 12: greedy algorithms."""
import algos as al
import data as da
import figs as fg
from figs import pic, steps
from gen_dp import W, bag_pic, items_pic

OUT = {}


def fr(x):
    return f"{x:g}" if abs(x - round(x, 2)) < 1e-9 else f"{x:.2f}"


# ---------------------------------------------------------------------- the trap graph
TRAP = da.graph({"S": (0, 0), "A": (1.9, 1.7), "B": (1.9, 0), "C": (1.9, -1.7), "D": (3.9, 2.3), "E": (3.9, 1.25), "F": (3.9, .4), "G": (3.9, -.4),
                 "H": (3.9, -1.25), "I": (3.9, -2.3), "T": (6.1, 0), "Z": (7.8, 0)},
                "S-A:1 S-B:10 S-C:100 A-D:2 A-E:1 B-F:100 B-G:100 C-H:200 C-I:20 D-T:2000 E-T:1000 F-T:500 G-T:200 H-T:1 I-T:5 T-Z:1")
greedy_p = [("S", "A"), ("A", "E"), ("E", "T"), ("T", "Z")]
best_p = [("S", "C"), ("C", "I"), ("I", "T"), ("T", "Z")]
wt = {(a, b): w for a, b, w in TRAP["edges"]}
GREEDY_SUM, BEST_SUM = sum(wt[e] for e in greedy_p), sum(wt[e] for e in best_p)
assert (GREEDY_SUM, BEST_SUM) == (1003, 126)


def trap():
    es = {e: "gtree,draw=c-bad" for e in greedy_p}
    es.update({e: "gtree" for e in best_p})
    vs = {v: "gN,draw=c-bad,fill=c-badbg" for v in "AE"}
    vs.update({v: "gT" for v in "CI"})
    s = fg.graph(TRAP, 1.05, v=vs, e=es, edef="gfade", weights=True)
    return s.replace("\\node[gW](nZ)", "\\node[gW,minimum size=8.5mm](nZ)").replace("{Z};", "{\\scriptsize Goal};")


OUT["12_trap"] = trap()


# ---------------------------------------------------------------------- activity selection
def axis(T, unit, y, t0=0, step=1, font="\\tiny"):
    b = [f"\\draw[-{{Stealth[length=1.3mm]}},c-mute,line width=.6pt] ({t0 * unit - .05:.2f},{y:.2f})--({T * unit + .25:.2f},{y:.2f});\n"]
    for t in range(t0, T + 1, step):
        b.append(f"\\draw[c-mute,line width=.5pt] ({t * unit:.2f},{y:.2f})--({t * unit:.2f},{y - .06:.2f}) node[below,font={font},inner sep=1pt]{{{t}}};\n")
    return "".join(b)


def gantt(acts, order, state, last=None, unit=.33, h=.27, T=None, font="\\tiny", axisfont="\\tiny", grid=True, numbers=False):
    """One row per activity in sorted order.  state: taken / no / now / todo / gone"""
    T = T or max(f for _, f in acts.values())
    n, b = len(order), []
    low = -(n - .4) * h
    if grid:
        for t in range(0, T + 1):
            b.append(f"\\draw[c-line!70,line width=.3pt] ({t * unit:.2f},{h * .6:.2f})--({t * unit:.2f},{low:.2f});\n")
    if last is not None and last > -1:
        b.append(f"\\fill[c-good!10] ({last * unit:.2f},{h * .6:.2f}) rectangle ({T * unit + .1:.2f},{low:.2f});\\draw[c-good,line width=1.1pt] ({last * unit:.2f},{h * .75:.2f})--({last * unit:.2f},{low:.2f});\n")
    for i, a in enumerate(order):
        s, f = acts[a]
        st = state.get(a, "todo")
        sty = {"taken": "draw=c-good,fill=c-goodbg,line width=1pt", "no": "draw=c-bad!60,fill=c-badbg,line width=.6pt", "now": "draw=c-now,fill=c-nowbg,line width=1.2pt",
               "todo": "draw=c-gray,fill=white,line width=.5pt", "gone": "draw=c-line,fill=c-soft,line width=.4pt"}[st]
        y = -i * h
        b.append(f"\\draw[{sty}] ({s * unit:.2f},{y - h * .4:.2f}) rectangle ({f * unit:.2f},{y + h * .4:.2f});\n")
        col = {"todo": "c-mute", "gone": "c-gray"}.get(st, "c-ink")
        b.append(f"\\node[font={font}\\bfseries,text={col},inner sep=0pt] at ({(s + f) / 2 * unit:.2f},{y:.2f}){{{a}}};\n")
        if numbers:
            b.append(f"\\node[font=\\scriptsize,text=c-mute,anchor=east] at (-.15,{y:.2f}){{$a_{{{a}}}$: {s}--{f}}};\n")
    b.append(axis(T, unit, low, 0, 1 if unit >= .28 else 2, axisfont))
    return pic("".join(b))


def act_steps(acts, cols=3, unit=.335, h=.27, q=0):
    """Round q + 1, one panel per activity.  Only the activities that are left are drawn."""
    r, items = al.activities(acts), []
    left, T = [st["act"] for st in r["steps"][q]], max(f for _, f in acts.values())
    state = {}
    for st in r["steps"][q]:
        a = st["act"]
        now = dict(state)
        now[a] = "now"
        first = st["last"] == float("-inf")
        cap = f"First one: \\good{{take}}. $F={st['f']}$." if first else (
            f"${st['s']}\\ge{st['last']}$: \\good{{take}}. $F={st['f']}$." if st["ok"] else f"${st['s']}<{st['last']}$: overlaps, \\bad{{no}}.")
        items.append((f"$a_{{{a}}}$: start {st['s']}, finish {st['f']}", gantt(acts, left, now, None if first else st["last"], unit, h, T) + f"\\capt{{{cap}}}"))
        state[a] = "taken" if st["ok"] else "no"
    return steps(cols, items)


def act_rounds(acts, unit):
    """Round 2, 3, ... with a small heading each."""
    out = []
    for q, steps_ in enumerate(al.activities(acts)["steps"][1:], 1):
        n = len(steps_)
        out.append(f"\\steprow{{Round {q + 1}: {n} {'activity is' if n == 1 else 'activities are'} left}}\n" + act_steps(acts, 3, unit, .27, q))
    return "".join(out)


def act_table(acts):
    r = al.activities(acts)
    k = len(r["schedules"])
    head = "Activity & " + " & ".join(f"$a_{{{a}}}$" for a in r["order"]) + "\\\\\\midrule\n"
    rows = ["start $s$ & " + " & ".join(str(acts[a][0]) for a in r["order"]) + "\\\\\n", "finish $f$ & " + " & ".join(f"\\textbf{{{acts[a][1]}}}" for a in r["order"]) + "\\\\\n"]
    for q, sch in enumerate(r["schedules"]):
        rows.append(f"round {q + 1}: $S_{q + 1}$ & " + " & ".join("\\cellcolor{c-goodbg}\\good{\\checkmark}" if a in sch else ("" if any(a in x for x in r["schedules"][:q]) else "\\textcolor{c-bad}{--}") for a in r["order"]) + "\\\\\n")
    return "{\\footnotesize\\setlength{\\tabcolsep}{4pt}\\renewcommand{\\arraystretch}{1.08}\\begin{tabular}{@{}l" + "c" * len(acts) + "@{}}\\toprule\n" + head + "".join(rows) + "\\bottomrule\\end{tabular}}"


def lanes(acts, unit=.82, h=.56):
    """One lane per schedule; idle time between two activities is hatched."""
    r = al.activities(acts)
    T = max(f for _, f in acts.values())
    b = []
    n = len(r["schedules"])
    for t in range(0, T + 1):
        b.append(f"\\draw[c-line,line width=.4pt,dashed] ({t * unit:.2f},{h * .55:.2f})--({t * unit:.2f},{-(n - .4) * h:.2f});\n")
    for q, sch in enumerate(r["schedules"]):
        y = -q * h
        b.append(f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-head] at (-.2,{y:.2f}){{$S_{q + 1}$}};\n")
        for a, c in zip(sch, sch[1:]):
            g0, g1 = acts[a][1], acts[c][0]
            if g1 > g0:
                b.append(f"\\fill[pattern=north east lines,pattern color=c-bad] ({g0 * unit:.2f},{y - .17:.2f}) rectangle ({g1 * unit:.2f},{y + .17:.2f});\n")
        for a in sch:
            s, f = acts[a]
            b.append(f"\\draw[draw=c-good,fill=c-goodbg,line width=1pt] ({s * unit:.2f},{y - .21:.2f}) rectangle ({f * unit:.2f},{y + .21:.2f});\\node[font=\\footnotesize\\bfseries] at ({(s + f) / 2 * unit:.2f},{y:.2f}){{$a_{{{a}}}$}};\n")
    b.append(axis(T, unit, -(n - .4) * h, 0, 1, "\\scriptsize"))
    return pic("".join(b))


for tag, acts in (("1", da.ACT_1), ("2", da.ACT_2), ("s", da.ACT_S), ("t", da.ACT_T)):
    r = al.activities(acts)
    T = max(f for _, f in acts.values())
    OUT[f"12_act{tag}_steps"] = act_steps(acts, 3, 4.75 / T, .27)
    OUT[f"12_act{tag}_rounds"] = act_rounds(acts, 4.75 / T)
    OUT[f"12_act{tag}_table"] = act_table(acts)
    OUT[f"12_act{tag}_lanes"] = lanes(acts, min(.95, 12.5 / T))
    OUT[f"12_act{tag}_best"] = ",\\quad ".join(f"$S_{q + 1}=\\{{{', '.join(f'a_{{{a}}}' for a in s)}\\}}$" for q, s in enumerate(r["schedules"]))
    OUT[f"12_act{tag}_first"] = f"\\textbf{{{len(r['schedules'][0])} activities}}: " + ", ".join(f"$a_{{{a}}}$" for a in r["schedules"][0])
    OUT[f"12_act{tag}_idle"] = f"${'+'.join(map(str, r['gaps']))}={r['idle']}$" if len(r["gaps"]) > 1 else str(r["idle"])


def bars(rows, unit=.62, h=.42, T=None):
    """rows = [(label, [(s, f, style, name)])]"""
    b = []
    sty = {"g": "draw=c-good,fill=c-goodbg,line width=1pt", "r": "draw=c-bad,fill=c-badbg,line width=1pt", "n": "draw=c-mute,fill=c-soft,line width=.6pt", "o": "draw=c-now,fill=c-nowbg,line width=1.1pt"}
    for i, (lab, xs) in enumerate(rows):
        y = -i * h
        if lab:
            b.append(f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-head] at (-.12,{y:.2f}){{{lab}}};\n")
        for s, f, st, nm in xs:
            b.append(f"\\draw[{sty[st]}] ({s * unit:.2f},{y - .15:.2f}) rectangle ({f * unit:.2f},{y + .15:.2f});\\node[font=\\scriptsize\\bfseries,inner sep=0pt] at ({(s + f) / 2 * unit:.2f},{y:.2f}){{{nm}}};\n")
    return pic("".join(b))


for i, (x, y, st, t) in enumerate([(3, 6, "g", "4--7"), (3.8, 6.8, "g", "5--8"), (1.7, 4.7, "r", "3--6")]):      # compatible or not
    OUT[f"12_comp{i + 1}"] = bars([("", [(0, 3, "g", "1--4")]), ("", [(x, y, st, t)])], .7, .5)
OUT["12_rule_short"] = bars([("", [(0, 3.3, "n", "a"), (3.5, 6.8, "n", "c")]), ("", [(2.6, 4.2, "r", "b")])], .62)
OUT["12_rule_start"] = bars([("", [(0, 6.8, "r", "a")]), ("", [(.5, 2.2, "n", "b"), (2.5, 4.2, "n", "c"), (4.6, 6.4, "n", "d")])], .62)
OUT["12_rule_finish"] = bars([("", [(0, 6.8, "n", "a")]), ("", [(.5, 2.2, "g", "b"), (2.5, 4.2, "g", "c"), (4.6, 6.4, "g", "d")])], .62)
OUT["12_exchange"] = pic("".join([
    "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n",
    "\\node[w,anchor=east] at (-.2,0){\\textbf{OPT}};\\node[w,anchor=east] at (-.2,-1){\\textbf{OPT}$^*$};\n",
    "\\draw[draw=c-bad,fill=c-badbg,line width=1pt] (.5,-.2) rectangle (3.2,.2);\\node[w] at (1.85,0){$a_k$};\n",
    "\\draw[draw=c-good,fill=c-goodbg,line width=1pt] (0,-1.2) rectangle (2.3,-.8);\\node[w] at (1.15,-1){$a_i$};\n",
    "".join(f"\\draw[draw=c-mute,fill=c-soft] ({s},{y - .2}) rectangle ({f},{y + .2});" for y in (0, -1) for s, f in ((3.6, 5.2), (5.4, 7.6), (8, 9.4))), "\n",
    "\\draw[c-good,dashed,line width=1pt] (2.3,.35)--(2.3,-1.45) node[below,w]{$a_i$ ends first};\\draw[c-bad,dashed,line width=1pt] (3.2,.35)--(3.2,-1.45);\n",
    "\\node[w,anchor=west,align=left] at (9.8,-.5){same number of activities,\\\\still no overlap};\n"]))


# ---------------------------------------------------------------------- fractional knapsack
def density(sizes, values, C, width=11.5, hmax=2.5):
    """Width = size, height = value per size, so the area of a bar is its value.  The bag ends at C."""
    r = al.fractional(sizes, values, C)
    tot = sum(sizes)
    u = width / tot
    top = max(v / s for s, v in zip(sizes, values))
    b, x = [W], 0.0
    used = {t["item"]: t for t in r["take"]}
    b.append(f"\\draw[-{{Stealth[length=1.6mm]}},c-mute] (0,0)--({width + .5:.2f},0) node[right,w]{{size}};\\draw[-{{Stealth[length=1.6mm]}},c-mute] (0,0)--(0,{hmax + .55:.2f}) node[above,w]{{VPUS}};\n")
    for i in r["order"]:
        s, v = sizes[i - 1], values[i - 1]
        h = v / s / top * hmax
        w = used[i]["used"] if i in used else 0
        if w:
            b.append(f"\\draw[draw=c-good,fill=c-goodbg,line width=1pt] ({x * u:.2f},0) rectangle ({(x + w) * u:.2f},{h:.2f});\n")
        if w < s:
            b.append(f"\\draw[draw=c-line,fill=c-soft,line width=.7pt] ({(x + w) * u:.2f},0) rectangle ({(x + s) * u:.2f},{h:.2f});\n")
        b.append(f"\\node[font=\\scriptsize\\bfseries,text=c-name,anchor=south,inner sep=1.5pt] at ({(x + s / 2) * u:.2f},{h:.2f}){{{fr(v / s)}}};\n")
        b.append(f"\\node[font=\\scriptsize,anchor=north,inner sep=2pt,align=center] at ({(x + s / 2) * u:.2f},0){{item {i}\\\\[-2pt]\\textcolor{{c-read}}{{size {s}}}}};\n")
        if w:
            b.append(f"\\node[font=\\footnotesize\\bfseries] at ({(x + w / 2) * u:.2f},{h / 2:.2f}){{{fr(used[i]['gain'])}}};\n")
        x += s
    b.append(f"\\draw[c-now,line width=1.6pt] ({C * u:.2f},-.12)--({C * u:.2f},{hmax + .4:.2f}) node[above,w,text=c-now]{{\\textbf{{bag full: {C}}}}};\n")
    return pic("".join(b))


def fr_table(sizes, values):
    r = al.fractional(sizes, values, 10 ** 9)
    n = len(sizes)
    rank = {i: k + 1 for k, i in enumerate(r["order"])}
    rows = [("item", [str(i) for i in range(1, n + 1)]), ("size $s$", [str(x) for x in sizes]), ("value $v$", [str(x) for x in values]),
            ("VPUS $=v/s$", [f"\\textbf{{{fr(v / s)}}}" for s, v in zip(sizes, values)]), ("order", [f"\\now{{{rank[i]}.}}" for i in range(1, n + 1)])]
    return "{\\small\\begin{tabular}{@{}l" + "c" * n + "@{}}\\toprule\n" + "\\\\\n".join(f"{a} & " + " & ".join(c) for a, c in rows) + "\\\\\\bottomrule\\end{tabular}}"


def fr_steps(sizes, values, C, cols=3):
    r, items, tot = al.fractional(sizes, values, C), [], 0.0
    width, h = 4.7, .62
    u = width / C
    for k, t in enumerate(r["take"]):
        b, x = [], 0.0
        b.append(f"\\draw[draw=c-ink,line width=1pt,fill=white] (0,0) rectangle ({width},{h});\n")
        for j, q in enumerate(r["take"][:k + 1]):
            new = j == k
            wd = q["used"] * u
            b.append(f"\\draw[draw={'c-now' if new else 'c-good'},fill={'c-nowbg' if new else 'c-goodbg'},line width=1pt] ({x:.2f},0) rectangle ({x + wd:.2f},{h});\\node[font=\\scriptsize\\bfseries] at ({x + wd / 2:.2f},{h / 2:.2f}){{{q['item']}}};\n")
            x += wd
        tot += t["gain"]
        whole = t["used"] == t["size"]
        frac = "all of it" if whole else f"only $\\frac{{{t['used']}}}{{{t['size']}}}$ fits"
        cap = f"Room {t['room']}, size {t['size']}: {frac}.\\\\" + (f"$+{t['value']}$" if whole else f"$+\\frac{{{t['used']}}}{{{t['size']}}}\\cdot{t['value']}={fr(t['gain'])}$") + f"\\quad Total \\textbf{{{fr(tot)}}}"
        items.append((f"{k + 1}. item {t['item']}", pic("".join(b)) + f"\\capt{{{cap}}}"))
    return steps(cols, items)


for tag, (s, v, C) in (("1", da.FR_1), ("2", da.FR_2), ("t", da.FR_T)):
    r = al.fractional(s, v, C)
    OUT[f"12_fr{tag}_table"] = fr_table(s, v)
    OUT[f"12_fr{tag}_steps"] = fr_steps(s, v, C)
    OUT[f"12_fr{tag}_density"] = density(s, v, C)
    parts = [f"item {t['item']}" + ("" if t["used"] == t["size"] else f" ($\\frac{{{t['used']}}}{{{t['size']}}}$)") for t in r["take"]]
    OUT[f"12_fr{tag}_best"] = f"value \\textbf{{{fr(r['best'])}}} with {', '.join(parts)}"
    OUT[f"12_fr{tag}_sum"] = "$" + "+".join(fr(t["gain"]) for t in r["take"]) + f"={fr(r['best'])}$"

# 0/1: the same rule fails
s, v, C = da.FR_1
OUT["12_01_greedy"] = bag_pic(s, v, C, [1, 2], 6.2)
best01 = al.knapsack(s, v, C)
assert best01["best"] == 220 and best01["items"] == [2, 3]
OUT["12_01_best"] = bag_pic(s, v, C, best01["items"], 6.2)
