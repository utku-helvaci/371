"""Step pictures for topic 18 (shortest paths)."""
import math

import algos as al
import data as da
import figs as fg
from figs import name, num, pic, steps

INF = math.inf
OUT = {}
W = "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n"
TIP = ",-{Stealth[length=2.3mm,width=2.1mm]}"
YES, NO = "\\good{\\checkmark}", "\\bad{no}"


def key(g, a, b):
    """The edge as it stands in the list (an edge without arrow has only one direction there)."""
    return (a, b) if any((a, b) == q[:2] for q in g["edges"]) else (b, a)


def add(a, w):
    """5+3 or 5-2, as text"""
    return f"{num(a)}\\,{'+' if w >= 0 else '\\textminus{}'}\\,{num(abs(w))}"


def compare(r):
    """8 < 10 yes / 14 > 13 no"""
    if r["du"] == INF:
        return f"{name(r['u'])} is not reached yet: {NO}"
    t = f"{add(r['du'], r['w'])} = "
    if r["better"]:
        return t + f"\\now{{{num(r['new'])}}} $<$ {num(r['old'])} {YES}"
    return t + f"{num(r['new'])} {'$=$' if r['new'] == r['old'] else '$>$'} {num(r['old'])} {NO}"


def state(g, scale, d, pi, done=(), now=None, looks=(), hot=(), extra=None, ring=(), **kw):
    """The graph with the distances: green = finished, orange = now, dashed green = best way so far, blue = looked at."""
    tip = TIP if g["directed"] else ""
    es = {}
    for v, u in pi.items():
        if u is not None:
            es[key(g, u, v)] = ("gtree" + tip) if v in done else ("gtree,line width=1.2pt,densely dashed" + tip)
    for r in looks:
        es[key(g, r["u"], r["v"])] = ("gnow" if r["better"] else "gcut") + tip
    es.update(extra or {})
    vs = {v: "gT" for v in done}
    if now is not None:
        vs[now] = "gN"
    lab = {v: (f"\\now{{{num(x)}}}" if v in hot else (f"\\muted{{{num(x)}}}" if x == INF else num(x))) for v, x in d.items()}
    return fg.graph(g, scale, v=vs, e=es, edef="gdfade" if g["directed"] else "gfade", lab=lab, weights=True, ring=ring, ring_gap=1.7, **kw)


# ---------------------------------------------------------------------- one vertex after the other: Dijkstra, and the DAG method
def vertex_steps(g, r, cols, scale, verb="take"):
    items, done = [], []
    for i, st in enumerate(r["steps"]):
        u = st["u"]
        done = done + [u]
        hot = [q["v"] for q in st["looks"] if q["better"]]
        body = state(g, scale, st["d"], st["pi"], [v for v in done if st["d"][v] < INF], u, st["looks"], hot)
        if st["d"][u] == INF:
            cap = f"{name(u)} is not reached: nothing to do."
        else:
            cap = "\\\\".join(f"{name(q['v'])}: {compare(q)}" for q in st["looks"]) or ("No open neighbour." if verb == "take" else "No arrow goes out.")
        items.append((f"Step {i + 1}: {verb} {name(u)}" + (f" ({num(st['d'][u])})" if verb == "take" else ""), body + f"\\capt{{{cap}}}"))
    return steps(cols, items)


def with_parent(d, pi, v):
    return num(d[v]) + (f"\\,{{\\scriptsize({name(pi[v])})}}" if pi[v] is not None else "")


def dist_table(g, r, first="take", gap=None):
    """One line per step, as in an exam: green = final now, orange = got better, gray = finished before."""
    V = sorted(g["pos"])
    wide = len(V) > 6
    lines = [f"start & & " + " & ".join("\\textbf{0}" if v == g["root"] else "$\\infty$" for v in V) + "\\\\\n"]
    done = []
    for i, st in enumerate(r["steps"]):
        hot = [q["v"] for q in st["looks"] if q["better"]]
        cells = []
        for v in V:
            t = with_parent(st["d"], st["pi"], v)
            if v == st["u"]:
                t = f"\\cellcolor{{c-goodbg}}\\textbf{{{t}}}"
            elif v in done:
                t = f"\\muted{{{num(st['d'][v])}}}"
            elif v in hot:
                t = f"\\now{{{t}}}"
            cells.append(t)
        done.append(st["u"])
        lines.append(f"{i + 1} & \\textbf{{{name(st['u'])}}} & " + " & ".join(cells) + "\\\\\n")
    return (f"{{{'\\footnotesize' if wide else '\\small'}\\setlength{{\\tabcolsep}}{{{gap or ('5pt' if wide else '9pt')}}}\\begin{{tabular}}{{@{{}}cc" + "c" * len(V) + "}\\toprule\n"
            f"Step & {first} & " + " & ".join(f"\\textbf{{{name(v)}}}" for v in V) + "\\\\\\midrule\n" + "".join(lines) + "\\bottomrule\\end{tabular}}")


def result(g, r, scale, root):
    """All shortest ways together: a tree."""
    reached = [v for v in r["d"] if r["d"][v] < INF]
    return state(g, scale, r["d"], r["pi"], reached)


def way(pi, v):
    out = [v]
    while pi[out[0]] is not None:
        out.insert(0, pi[out[0]])
    return out


def ways(r, root, only=None):
    """a: a -> b -> c, one line per vertex"""
    return ",\\quad ".join("$\\to$".join(map(name, way(r["pi"], v))) for v in (only or r["d"]) if v != root)


def route(g, r, goal, scale):
    p = way(r["pi"], goal)
    tip = TIP if g["directed"] else ""
    return fg.graph(g, scale, v={v: "gN" for v in p}, e={key(g, a, b): "gnow" + tip for a, b in zip(p, p[1:])}, edef="gdfade" if g["directed"] else "gfade",
                    lab={v: num(x) for v, x in r["d"].items()}, weights=True)


def dist_line(r):
    return ",\\enspace ".join(f"{name(v)} {num(x)}" for v, x in r["d"].items())


D1, D2, D3 = al.dijkstra(da.SP_1, "s"), al.dijkstra(da.SP_2, "a"), al.dijkstra(da.SP_2, "i")
for tag, g, r, sc, goal in [("1", da.SP_1, D1, 1.0, "x"), ("2", da.SP_2, D2, .645, "e"), ("3", dict(da.SP_2, root="i"), D3, .645, "e")]:
    OUT[f"18_{tag}_graph"] = fg.graph(g, sc * 1.25, weights=True, v={g["root"]: "gN"})
    OUT[f"18_{tag}_steps"] = vertex_steps(g, r, 3, sc)
    OUT[f"18_{tag}_table"] = dist_table(g, r)
    OUT[f"18_{tag}_result"] = result(g, r, sc * 1.2, g["root"])
    OUT[f"18_{tag}_route"] = route(g, r, goal, sc * 1.2)
    OUT[f"18_{tag}_dist"] = dist_line(r)
    OUT[f"18_{tag}_way"] = "$\\to$".join(map(name, way(r["pi"], goal)))
OUT["18_card"] = result(da.SP_1, D1, 1.0, "s")

# ---------------------------------------------------------------------- Dijkstra and a negative edge
N = al.dijkstra(da.SP_NEG, "s")
S4 = .86
neg = []
for i, st in enumerate(N["steps"][:3]):
    hot = [q["v"] for q in st["looks"] if q["better"]]
    extra = {("b", "a"): "gbad,solid" + TIP} if st["u"] == "b" else None
    cap = {"s": "a: 2, b: 3.", "a": "a is the nearest, so a is finished.\\\\c: 2\\,+\\,1 = \\now{3}", "b": "a: 3\\,\\textminus{}\\,2 = 1 is better than 2,\\\\but a is \\bad{already finished}."}[st["u"]]
    neg.append((f"Step {i + 1}: take {st['u']}", state(da.SP_NEG, S4, st["d"], st["pi"], st["done"], st["u"], st["looks"], hot, extra=extra) + f"\\capt{{{cap}}}"))
true = al.bellman_ford(da.SP_NEG, "s")
neg.append(("The truth", state(da.SP_NEG, S4, true["d"], true["pi"], list(true["d"]), hot=["a", "c"]) + "\\capt{s, b, a, c: 3\\,\\textminus{}\\,2\\,+\\,1 = \\good{2}\\\\Dijkstra says 3: \\bad{wrong}.}"))
OUT["18_4_steps"] = steps(4, neg)
assert N["d"]["c"] == 3 and true["d"] == dict(s=0, a=1, b=3, c=2)


# ---------------------------------------------------------------------- Bellman-Ford
def edge_steps(g, r, passes, cols, scale, only_better=False, end=()):
    """One panel per edge; end = panels after the last one."""
    items = []
    n = len(al.arcs(g))
    for p in passes:
        d = {v: 0 if v == g["root"] else INF for v in g["pos"]} if p == 1 else r["passes"][p - 2]["d"]
        pi = {v: None for v in g["pos"]} if p == 1 else r["passes"][p - 2]["pi"]
        for i, q in enumerate(r["passes"][p - 1]["looks"]):
            if q["better"] or not only_better:
                body = state(g, scale, q["d"], q["pi"], now=None, looks=[q], hot=[q["v"]] if q["better"] else [], ring=[q["v"]] if q["better"] else [])
                cap = f"{name(q['v'])}: {compare(q)}"
                items.append((f"Pass {p}, edge {i + 1} of {n}: {name(q['u'])}$\\to${name(q['v'])}", body + f"\\capt{{{cap}}}"))
            d, pi = q["d"], q["pi"]
    return steps(cols, items + list(end))


def closing(title, table, words):
    """The last panel of a pass, two columns wide: the values and what they tell us."""
    return (title, f"{table}\\par\\vspace{{1.5mm}}{words}", "raster multicolumn=2,valign=center")


def pass_table(g, r, passes, font="\\footnotesize", sep="5pt"):
    """All edges in all passes: the calculation, orange if the value gets better."""
    n = len(al.arcs(g))
    lines = []
    for i in range(n):
        q0 = r["passes"][0]["looks"][i]
        cells = []
        for p in passes:
            q = r["passes"][p - 1]["looks"][i]
            if q["du"] == INF:
                cells.append(f"\\muted{{{name(q['u'])} = $\\infty$}}")
            elif q["better"]:
                cells.append(f"\\cellcolor{{c-nowbg}}{add(q['du'], q['w'])} = \\textbf{{{num(q['new'])}}} $<$ {num(q['old'])}")
            else:
                cells.append(f"\\muted{{{add(q['du'], q['w'])} = {num(q['new'])} {'$=$' if q['new'] == q['old'] else '$>$'} {num(q['old'])}}}")
        lines.append(f"{i + 1}. {name(q0['u'])}$\\to${name(q0['v'])} ({num(q0['w'])}) & " + " & ".join(cells) + "\\\\\n")
    return (f"{{{font}\\setlength{{\\tabcolsep}}{{{sep}}}\\begin{{tabular}}{{@{{}}l" + "l" * len(passes) + "}\\toprule\nedge & "
            + " & ".join(f"\\textbf{{pass {p}}}" for p in passes) + "\\\\\\midrule\n" + "".join(lines) + "\\bottomrule\\end{tabular}}")


def after_table(g, r, passes):
    V = sorted(g["pos"])
    old = {v: 0 if v == g["root"] else INF for v in V}
    lines = ["start & " + " & ".join(num(old[v]) for v in V) + "\\\\\n"]
    for p in passes:
        d = r["passes"][p - 1]["d"]
        lines.append(f"after pass {p} & " + " & ".join(f"\\now{{{num(d[v])}}}" if d[v] != old[v] else num(d[v]) for v in V) + "\\\\\n")
        old = d
    return ("{\\small\\setlength{\\tabcolsep}{9pt}\\begin{tabular}{@{}l" + "c" * len(V) + "@{}}\\toprule\n & " + " & ".join(f"\\textbf{{{name(v)}}}" for v in V)
            + "\\\\\\midrule\n" + "".join(lines) + "\\bottomrule\\end{tabular}}")


B1, B2, BN = al.bellman_ford(da.BF_1, "s"), al.bellman_ford(da.BF_2, "s"), al.bellman_ford(da.BF_1N, "s")
OUT["18_5_graph"] = fg.graph(da.BF_1, 1.2, weights=True, v={"s": "gN"})
OUT["18_5_steps1"] = edge_steps(da.BF_1, B1, [1], 3, 1.0, end=[closing("The values after pass 1", after_table(da.BF_1, B1, [1]), "Some values got better, so we make another pass.")])
OUT["18_5_steps2"] = edge_steps(da.BF_1, B1, [2], 3, 1.0, end=[closing("The values after pass 2", after_table(da.BF_1, B1, [1, 2]), "w and x got better, so we make another pass.")])
OUT["18_5_table"] = pass_table(da.BF_1, B1, [1, 2, 3], "\\small", "9pt")
OUT["18_5_result"] = result(da.BF_1, B1, 1.15, "s")
OUT["18_5_dist"] = dist_line(B1)
OUT["18_6_graph"] = fg.graph(da.BF_2, 1.2, weights=True, v={"s": "gN"})
OUT["18_6_steps"] = edge_steps(da.BF_2, B2, [1, 2, 3, 4], 3, 1.0, True, [closing("The values after each pass", after_table(da.BF_2, B2, [1, 2, 3, 4, 5]), "Pass 5 is the check. Nothing changes.")])
OUT["18_6_table"] = pass_table(da.BF_2, B2, [1, 2, 3, 4, 5], "\\footnotesize", "4.5pt")
OUT["18_6_result"] = result(da.BF_2, B2, 1.15, "s")
OUT["18_6_dist"] = dist_line(B2)
CYC = [("v", "u"), ("u", "w"), ("w", "x"), ("x", "v")]
OUT["18_7_graph"] = fg.graph(da.BF_1N, 1.3, weights=True, v={"s": "gW", **{q: "gv,fill=c-badbg,draw=c-bad" for q in "uvwx"}}, e={q: "gtree,draw=c-bad" + TIP for q in CYC}, edef="gdfade")


def cycle_steps(g, r, scale):
    """The values after each pass: they fall and fall."""
    items, old = [], {v: 0 if v == g["root"] else INF for v in g["pos"]}
    red = {q: "gtree,draw=c-bad" + TIP for q in CYC}
    for p, st in enumerate(r["passes"], 1):
        d = st["d"]
        new = [v for v in sorted(d) if d[v] != old[v]]
        lab = {v: f"\\now{{{num(x)}}}" if v in new else num(x) for v, x in d.items()}
        words = [f"\\mbox{{{name(v)}: \\now{{{num(d[v])}}} $<$ {num(old[v])}}}" for v in new]
        rows = [",\\enspace ".join(words[i:i + 2]) for i in range(0, len(words), 2)]
        items.append((f"After pass {p}" + (": the check" if p == 5 else ""), fg.graph(g, scale, e=red, edef="gdfade", lab=lab, weights=True) + f"\\capt{{{'\\\\'.join(rows)}}}"))
        old = d
    items.append(("What does it mean?", "After pass 4 the values\\\\should be final.\\\\[1.5mm]But pass 5 still makes\\\\four values smaller.\\\\[1.5mm]\\bad{So there is a negative cycle.}", "valign=center"))
    return steps(3, items)


OUT["18_7_steps"] = cycle_steps(da.BF_1N, BN, 1.0)
OUT["18_7_table"] = pass_table(da.BF_1N, BN, [1, 2, 3, 4, 5], "\\footnotesize", "4.5pt")
assert [p["changed"] for p in BN["passes"]] == [True] * 5
assert [p["changed"] for p in B1["passes"]] == [True, True, False, False, False] and [p["changed"] for p in B2["passes"]] == [True] * 4 + [False]

# ---------------------------------------------------------------------- graphs without a cycle
G1, G2 = al.dag_paths(da.DAG_1, "s", list("rstxyz")), al.dag_paths(da.DAG_2, "a", list("abcdefghi"))
OUT["18_8_graph"] = fg.graph(da.DAG_1, 1.3, weights=True, v={"s": "gN"})
OUT["18_8_steps"] = vertex_steps(da.DAG_1, G1, 2, .98, "look at")
OUT["18_8_table"] = dist_table(da.DAG_1, G1, "vertex")
OUT["18_8_result"] = result(da.DAG_1, G1, 1.25, "s")
OUT["18_8_dist"] = dist_line(G1)
OUT["18_9_graph"] = fg.graph(da.DAG_2, .8, weights=True, v={"a": "gN"})
OUT["18_9_steps"] = vertex_steps(da.DAG_2, G2, 3, .645, "look at")
OUT["18_9_table"] = dist_table(da.DAG_2, G2, "vertex")
OUT["18_9_result"] = result(da.DAG_2, G2, .78, "a")
OUT["18_9_dist"] = dist_line(G2)


# ---------------------------------------------------------------------- all pairs
def matrix(V, val, k=None, hot=(), head="D", good=(), cw=.62, ch=.46):
    """Row = from, column = to.  Row and column k are blue, changed boxes orange."""
    g = fg.Grid(cw, ch)
    g.text(0, 0, head, "c-head", True)
    for i, v in enumerate(V):
        g.text(0, i + 1, name(v), "c-now" if v == k else "c-mute", True)
        g.text(i + 1, 0, name(v), "c-now" if v == k else "c-mute", True)
        for j, u in enumerate(V):
            c = (v, u)
            fill = "c-nowbg" if c in hot else ("c-goodbg" if c in good else ("c-readbg" if k in c else ("c-soft" if v == u else None)))
            t = val[c]
            t = num(t) if not isinstance(t, str) else t
            g.cell(i + 1, j + 1, t, fill, "c-now!75!black" if c in hot else ("c-line!60!c-mute" if t == "$\\infty$" else None), c in hot or c in good)
    for c in hot:
        g.frame(V.index(c[0]) + 1, V.index(c[1]) + 1, lw=1.2)
    return g.tex()


def fw_rounds(g, r, scale, per=1, calc_w=7.0, cw=.62):
    V, items = r["V"], []
    for q in r["rounds"]:
        k = q["k"]
        if k is None:
            gr = fg.graph(g, scale, weights=True)
            mid = "Only the edges of the graph.\\par No edge: $\\infty$.\\par From a vertex to itself: 0."
            title = "Start $D^{(0)}$: no stop allowed"
            m = matrix(V, q["D"], head="$D^{(0)}$", cw=cw)
        else:
            tip = TIP if g["directed"] else ""
            es = {(a, b): ("gcut" + tip if b == k else "gnow" + tip) for a, b, _ in g["edges"] if k in (a, b)}
            gr = fg.graph(g, scale, weights=True, v={k: "gN"}, e=es, edef="gdfade")
            lines = []
            for p in q["looks"]:
                if INF in (p["a"], p["b"]):
                    continue
                t = f"{name(p['i'])}$\\to${name(p['j'])}: {add(p['a'], p['b'])} = "
                s = p["a"] + p["b"]
                t += f"\\now{{{num(s)}}} $<$ {num(p['old'])} {YES}" if p["better"] else f"\\muted{{{num(s)} {'$=$' if s == p['old'] else '$>$'} {num(p['old'])}}}"
                lines.append(t)
            rows = math.ceil(len(lines) / per)
            mid = "\\begin{tabular}{@{}" + "@{\\hspace{5mm}}".join("l" * per) + "@{}}" + "\\\\\n".join(" & ".join(lines[a + b * rows] if a + b * rows < len(lines) else "" for b in range(per)) for a in range(rows)) + "\\end{tabular}"
            if len(lines) < len(q["looks"]):
                mid += "\\par\\vspace{1mm}{\\scriptsize\\color{c-mute}Other pairs: one half is $\\infty$.}"
            title = f"Round {k}: the stop {name(k)} is allowed"
            m = matrix(V, q["D"], k, [(p["i"], p["j"]) for p in q["looks"] if p["better"]], f"$D^{{({k})}}$", cw=cw)
        body = (f"\\begin{{tabular}}{{@{{}}c@{{\\hspace{{7mm}}}}>{{\\centering\\arraybackslash}}m{{{calc_w}cm}}@{{\\hspace{{5mm}}}}c@{{}}}}"
                f"\\raisebox{{-.5\\height}}{{{gr}}} & {mid} & \\raisebox{{-.5\\height}}{{{m}}}\\end{{tabular}}")
        items.append((title, body))
    return steps(1, items)


def pred(r):
    return {c: ("--" if p is None else name(p)) for c, p in r["P"].items()}


F1, F2 = al.floyd_warshall(da.FW_1), al.floyd_warshall(da.FW_2)
OUT["18_10_steps"] = fw_rounds(da.FW_1, F1, .95, 1, 6.2, .66)
OUT["18_10_D"] = matrix(F1["V"], F1["D"], head="$D$", cw=.72, ch=.5)
OUT["18_10_P"] = matrix(F1["V"], pred(F1), head="$P$", good=[("1", "3"), ("1", "4"), ("1", "2")], cw=.72, ch=.5)
OUT["18_10_way"] = fg.graph(da.FW_1, 1.0, weights=True, v={q: "gN" for q in "1243"}, e={q: "gnow" + TIP for q in [("1", "2"), ("2", "4"), ("4", "3")]}, edef="gdfade")
OUT["18_11_graph"] = fg.graph(da.FW_2, 1.0, weights=True)
OUT["18_11_steps"] = fw_rounds(da.FW_2, F2, .78, 2, 7.6, .6)
OUT["18_11_D"] = matrix(F2["V"], F2["D"], head="$D$", cw=.72, ch=.5)
OUT["18_11_P"] = matrix(F2["V"], pred(F2), head="$P$", good=[("1", "3"), ("1", "4"), ("1", "5")], cw=.72, ch=.5)
assert al.fw_path(F2, "1", "3") == ["1", "5", "4", "3"]


def war_rounds(g, r, scale):
    V, items = r["V"], []
    for q in r["rounds"]:
        k = q["k"]
        if k is None:
            gr, m = fg.graph(g, scale), matrix(V, q["R"], head="$R$", cw=.52, ch=.44)
            title, cap = "Start: the edges", "1 = there is an arrow."
        else:
            es = {(a, b): ("gcut" + TIP if b == k else "gnow" + TIP) for a, b, _ in g["edges"] if k in (a, b)}
            gr = fg.graph(g, scale, v={k: "gN"}, e=es, edef="gdfade")
            m = matrix(V, q["R"], k, q["new"], "$R$", cw=.52, ch=.44)
            title = f"Round {k}: the stop {name(k)} is allowed"
            cap = ",\\enspace ".join(f"\\mbox{{{name(i)}$\\to${name(k)}$\\to${name(j)}}}" for i, j in q["new"])
            cap = f"New: {cap}" if cap else "Nothing new."
        items.append((title, f"\\raisebox{{-.5\\height}}{{{gr}}}\\hspace{{9mm}}\\raisebox{{-.5\\height}}{{{m}}}\\capt{{{cap}}}"))
    items.append(("How to read the last table", "\\textbf{Row 3} has a 1 at 1, 2 and 4:\\\\3 can reach 1, 2 and 4.\\\\[1.5mm]\\textbf{Column 3} has only 0:\\\\nobody can reach 3.\\\\[1.5mm]"
                  "\\textbf{1 on the diagonal} (2 and 4):\\\\we can come back, so there is a cycle.", "valign=center"))
    return steps(2, items)


OUT["18_12_steps"] = war_rounds(da.WAR_1, al.warshall(da.WAR_1), .95)

# ---------------------------------------------------------------------- the idea, words
IDEA = da.graph({"s": (0, 0), "a": (1.3, 1.2), "b": (3.2, 1.2), "g": (4.5, 0)}, "s-g:10 s-a:3 a-b:2 b-g:3", True, root="s")
OUT["18_idea_few"] = fg.graph(IDEA, .95, weights=True, v={q: "gv,fill=c-badbg,draw=c-bad" for q in "sg"}, e={("s", "g"): "gtree,draw=c-bad" + TIP}, edef="gdfade")
OUT["18_idea_short"] = fg.graph(IDEA, .95, weights=True, v={q: "gT" for q in "sabg"}, e={q: "gdtree" for q in [("s", "a"), ("a", "b"), ("b", "g")]}, edef="gdfade")


def relax_pic(du, w, dv):
    new = du + w
    b = [W, "\\node[gT,minimum size=6.4mm](u) at (0,0){u};\\node[gW,minimum size=6.4mm](v) at (2.7,0){v};\n",
         f"\\draw[{'gdnow' if new < dv else 'gcut' + TIP}] (u) -- node[gw]{{{w}}} (v);\\node[gl,above=1mm of u]{{{du}}};\n"]
    if new < dv:
        b.append(f"\\node[gl,above=1mm of v](o){{\\muted{{{dv}}}}};\\draw[c-bad,line width=.8pt] ([xshift=-.5mm]o.south west)--([xshift=.5mm]o.north east);\\node[gl,right=1.2mm of o,text=c-now]{{{new}}};\n")
    else:
        b.append(f"\\node[gl,above=1mm of v]{{{dv}}};\n")
    return pic("".join(b))


OUT["18_relax_yes"], OUT["18_relax_no"] = relax_pic(5, 3, 10), relax_pic(5, 3, 7)
NC = da.graph({"A": (0, 0), "B": (1.6, 1.1), "C": (3.2, 0)}, "A-B:1 B-C:-3 C-A:1", True)
OUT["18_negcycle"] = fg.graph(NC, 1.0, weights=True, v={q: "gv,fill=c-badbg,draw=c-bad" for q in "ABC"}, edef="gtree,draw=c-bad" + TIP)


def which():
    """Four questions, each with its algorithm below."""
    q = [("All pairs?", "Floyd--Warshall"), ("No weights?", "BFS (topic 13)"), ("Arrows, but\\\\no cycle?", "topological order,\\\\one pass"), ("A negative\\\\weight?", "Bellman--Ford")]
    dx = 3.55
    b = [W, "\\tikzset{q/.style={draw=c-head,fill=c-soft,rounded corners=1mm,font=\\bfseries\\footnotesize,align=center,minimum width=24mm,minimum height=9.5mm,inner sep=2pt},"
            "a/.style={draw=c-good,fill=c-goodbg,line width=1pt,rounded corners=1mm,font=\\bfseries\\footnotesize,align=center,minimum width=28mm,minimum height=9.5mm,inner sep=2pt},"
            "l/.style={-{Stealth[length=2mm]},c-mute,line width=1pt},t/.style={font=\\footnotesize\\bfseries,inner sep=1.5pt,text=c-ink}}\n"]
    for i, (x, y) in enumerate(q):
        b.append(f"\\node[q](q{i}) at ({i * dx},0){{{x}}};\\node[a](a{i}) at ({i * dx},-1.75){{{y}}};\\draw[l](q{i})--node[t,right]{{yes}}(a{i});\n")
    b.append(f"\\node[a,minimum width=18mm](a4) at ({3 * dx + 2.95},0){{Dijkstra}};\n")
    b.append("".join(f"\\draw[l](q{i})--node[t,above]{{no}}(q{i + 1});" for i in range(3)) + "\\draw[l](q3)--node[t,above]{no}(a4);\n")
    return pic("".join(b))


OUT["18_which"] = which()
