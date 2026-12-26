"""Step pictures for topics 13 (BFS), 14 (DFS) and 15 (minimum spanning trees)."""
import math

import algos as al
import data as da
import figs as fg
from figs import name, num, pic, row, steps

INF = math.inf
OUT = {}                       # file name -> TeX code, written by make_figures.py


def adj(g, special=None):
    a = al.adjacency(sorted(g["pos"]), g["edges"], g["directed"])
    a.update(special or {})
    return a


# ---------------------------------------------------------------------- trees
def layout(pi, order):
    """x = place among the leaves, y = depth.  order = the order in which the vertices were found."""
    kids = {v: [] for v in order}
    roots = []
    for v in order:
        (kids[pi[v]] if pi[v] is not None else roots).append(v)
    x, depth, nxt = {}, {}, [0.0]

    def walk(v, d):
        depth[v] = d
        if not kids[v]:
            x[v] = nxt[0]
            nxt[0] += 1
        else:
            for k in kids[v]:
                walk(k, d + 1)
            x[v] = (x[kids[v][0]] + x[kids[v][-1]]) / 2

    for r in roots:
        walk(r, 0)
        nxt[0] += 0.35
    return x, depth, kids


def tree_down(pi, order, directed, dx=1.0, dy=0.95, lab=None, level_names=None, style="gT"):
    x, depth, _ = layout(pi, order)
    b = []
    if level_names:
        for d in range(max(depth.values()) + 1):
            b.append(f"\\node[anchor=east,font=\\footnotesize,text=c-mute] at (-0.75,{-d * dy:.2f}){{{level_names(d)}}};\n")
            b.append(f"\\draw[c-line,dashed] (-0.7,{-d * dy:.2f})--({max(x.values()) * dx + .7:.2f},{-d * dy:.2f});\n")
    for v in order:
        b.append(f"\\node[{style}](n{v}) at ({x[v] * dx:.3f},{-depth[v] * dy:.3f}){{{name(v)}}};\n")
    for v in order:
        if pi[v] is not None:
            b.append(f"\\draw[{'gdtree' if directed else 'gtree'}] (n{pi[v]})--(n{v});\n")
    for v, t in (lab or {}).items():
        b.append(f"\\node[gl,right=.4mm of n{v}]{{{t}}};\n")
    return pic("".join(b))


def tree_right(pi, order, directed, dx=1.15, dy=0.85, lab=None):
    x, depth, _ = layout(pi, order)
    dx = min(dx, 7 / max(depth.values()))
    b = []
    for v in order:
        b.append(f"\\node[gT](n{v}) at ({depth[v] * dx:.3f},{-x[v] * dy:.3f}){{{name(v)}}};\n")
    for v in order:
        if pi[v] is not None:
            b.append(f"\\draw[{'gdtree' if directed else 'gtree'}] (n{pi[v]})--(n{v});\n")
    for v, t in (lab or {}).items():
        b.append(f"\\node[gl,above=.3mm of n{v}]{{{t}}};\n")
    return pic("".join(b))


# ---------------------------------------------------------------------- DFS
def times(st, v):
    s, e = st["start"].get(v), st["end"].get(v)
    return "" if s is None else f"{s}/{'' if e is None else e}"


def dfs_steps(g, r, cols, scale, size=None, topo=False):
    """topo: also show the list of topic 17; a finished vertex goes to its front."""
    items = []
    edges = [(a, b) for a, b, _ in g["edges"]]
    first = True
    for st in r["steps"]:
        v, p = st["v"], st["pi"][st["v"]]
        col = {u: {"W": "gW", "G": "gG", "B": "gB"}[c] for u, c in st["color"].items()}
        es = {}
        for u, q in st["pi"].items():
            if q is not None and st["color"][u] != "W":
                es[(q, u) if (q, u) in edges else (u, q)] = "gdtree" if g["directed"] else "gtree"
        arrow = r"$\rightarrow$" if g["directed"] else "--"
        if st["kind"] == "start":
            title = f"Time {st['t']}: {name(v)} starts"
            if p is None:
                cap = f"Start at {name(v)}." if first else f"{name(v)} is still white: new tree."
                first = False
            else:
                es[(p, v) if (p, v) in edges else (v, p)] = "gdnow" if g["directed"] else "gnow"
                cap = f"{name(p)} {arrow} {name(v)}: {name(v)} is white, go in."
        else:
            title = f"Time {st['t']}: {name(v)} ends"
            cap = f"No white neighbour. Back to {name(p)}." if p is not None else f"{name(v)} is black. Tree finished."
            if topo:
                cap = f"No white neighbour: \\now{{{name(v)}}} goes to the front of the list."
        body = fg.graph(g, scale, v=col, e=es, lab={u: times(st, u) for u in col}, ring=[v], size=size)
        body += "\\par\\vspace{.6mm}" + row("Stack", st["stack"], top=True)
        if topo:
            done = sorted(st["end"], key=st["end"].get, reverse=True)
            body += "\\par\\vspace{.8mm}" + row("List", done, new=[v] if st["kind"] == "end" else [])
        body += f"\\capt{{{cap}}}"
        items.append((title, body))
    return steps(cols, items)


def timeline(r, t0, unit=0.92, bar=0.36, gap=0.52):
    order = sorted(r["start"], key=r["start"].get)
    _, depth, _ = layout(r["pi"], order)
    T = max(r["end"].values())
    low = -(max(depth.values()) + 1) * gap - .05
    b = []
    for t in range(t0, T + 1):
        x = (t - t0) * unit
        b.append(f"\\draw[c-line,dashed] ({x:.2f},0)--({x:.2f},{low:.2f});\n")
        b.append(f"\\node[font=\\scriptsize\\bfseries,text=c-mute,anchor=south] at ({x:.2f},.03){{{t}}};\n")
    b.append(f"\\draw[-{{Stealth}},c-mute,line width=.7pt] (-.15,0)--({(T - t0) * unit + .55:.2f},0) node[right,font=\\scriptsize]{{time}};\n")
    for v in order:
        x0, x1 = (r["start"][v] - t0) * unit, (r["end"][v] - t0) * unit
        y = -(depth[v] + .75) * gap
        b.append(f"\\draw[fill=c-goodbg,draw=c-good,line width=.8pt,rounded corners=.4mm] ({x0:.2f},{y - bar / 2:.2f}) rectangle ({x1:.2f},{y + bar / 2:.2f});\n")
        b.append(f"\\node[font=\\footnotesize\\bfseries] at ({(x0 + x1) / 2:.2f},{y:.2f}){{{name(v)}}};\n")
    return pic("".join(b))


def dfs_result(g, r, scale):
    """The finished graph with tree edges and both times."""
    edges = [(a, b) for a, b, _ in g["edges"]]
    es = {}
    for u, q in r["pi"].items():
        if q is not None:
            es[(q, u) if (q, u) in edges else (u, q)] = "gdtree" if g["directed"] else "gtree"
    fade = "gdfade" if g["directed"] else "gfade"
    return fg.graph(g, scale, v={v: "gT" for v in g["pos"]}, e=es, edef=fade,
                    lab={v: f"{r['start'][v]}/{r['end'][v]}" for v in g["pos"]})


def adj_table(a):
    """Adjacency lists as one small picture: vertex, arrow, neighbours in visiting order."""
    b, y = [], 0
    for v, ns in a.items():
        b.append(f"\\node[draw=c-head,fill=c-soft,font=\\bfseries\\scriptsize,minimum size=3.7mm,inner sep=0pt] at (0,{y:.2f}){{{name(v)}}};\n")
        b.append(f"\\draw[-{{Stealth[length=1.3mm]}},c-mute] (.2,{y:.2f})--(.42,{y:.2f});\n")
        for i, u in enumerate(ns):
            b.append(f"\\node[draw=c-line,font=\\scriptsize,minimum size=3.7mm,inner sep=0pt] at ({.62 + i * .38:.2f},{y:.2f}){{{name(u)}}};\n")
        if not ns:
            b.append(f"\\node[font=\\scriptsize\\itshape,text=c-mute,anchor=west,inner sep=1pt] at (.44,{y:.2f}){{none}};\n")
        y -= .43
    return pic("".join(b))


# the board starts A with E, before B
D1 = al.dfs(adj(da.DFS_1, {"A": ["E", "B"]}), sorted(da.DFS_1["pos"]))
D1b = al.dfs(adj(da.DFS_1), sorted(da.DFS_1["pos"]))
D2 = al.dfs(adj(da.DFS_2), sorted(da.DFS_2["pos"]))
D3 = al.dfs(adj(da.G_L7), sorted(da.G_L7["pos"]))
D4 = al.dfs(adj(da.G_T5), sorted(da.G_T5["pos"]))
S2ADJ = adj(da.DFS_S2, {"s": ["w", "v"]})
D5 = al.dfs(adj(da.DFS_S1), sorted(da.DFS_S1["pos"]), 1)
D6 = al.dfs(S2ADJ, ["x", "y", "z", "s", "t", "u", "v", "w"], 1)
for tag, g, r, a, t0, sc in [("1", da.DFS_1, D1, adj(da.DFS_1, {"A": ["E", "B"]}), 0, .78), ("2", da.DFS_2, D2, adj(da.DFS_2), 0, .68),
                             ("3", da.G_L7, D3, adj(da.G_L7), 0, .625), ("4", da.G_T5, D4, adj(da.G_T5), 0, .66),
                             ("5", da.DFS_S1, D5, adj(da.DFS_S1), 1, .85), ("6", da.DFS_S2, D6, S2ADJ, 1, .7)]:
    order = sorted(r["start"], key=r["start"].get)
    OUT[f"14_{tag}_steps"] = dfs_steps(g, r, 3, sc)
    OUT[f"14_{tag}_graph"] = fg.graph(g, sc * 1.25)
    OUT[f"14_{tag}_adj"] = adj_table(a)
    OUT[f"14_{tag}_result"] = dfs_result(g, r, sc * 1.25)
    OUT[f"14_{tag}_tree"] = tree_right(r["pi"], order, g["directed"])
    n = 2 * len(order)
    OUT[f"14_{tag}_timeline"] = timeline(r, t0, unit=min(.95, 15.8 / n))
OUT["14_1b_result"] = dfs_result(da.DFS_1, D1b, .95)

# the idea: BFS and DFS on the tree of the notebook
KIDS = {"a": "bcd", "b": "ef", "c": "g", "d": "", "e": "h", "f": "j", "g": "", "h": "k", "j": "", "k": ""}
TPI = {c: p for p, cs in KIDS.items() for c in cs}
TPI["a"] = None


def order_tree(kind):
    seq, Q, states = [], ["a"], [["a"]]
    while Q:
        u = Q.pop(0)
        seq.append(u)
        Q = Q + list(KIDS[u]) if kind == "bfs" else list(KIDS[u]) + Q
        states.append(list(Q))
    return seq, states


def idea_tree(kind):
    seq, _ = order_tree(kind)
    x, depth, _ = layout(TPI, order_tree("dfs")[0])
    b = []
    for v in x:
        b.append(f"\\node[gv,fill=c-soft,minimum size=6mm](n{v}) at ({x[v] * 1.75:.2f},{-depth[v] * 1.12:.2f}){{{v}}};\n")
    for v, p in TPI.items():
        if p:
            b.append(f"\\draw[ge] (n{p})--(n{v});\n")
    for i, v in enumerate(seq):
        b.append(f"\\node[circle,fill=c-now,text=white,font=\\bfseries\\scriptsize,inner sep=0pt,minimum size=3.9mm] at ([xshift=2.9mm,yshift=2.4mm]n{v}){{{i + 1}}};\n")
    return pic("".join(b))


def idea_states(kind):
    seq, states = order_tree(kind)
    b = []
    for i, Q in enumerate(states):
        out = seq[i - 1] if i else None
        new = list(KIDS[out]) if out else ["a"]
        b.append(row("", Q, new=new, out=out))
    half = (len(b) + 1) // 2
    return "\\begin{tabular}{@{}l@{\\hspace{4mm}}l@{}}" + "\\\\[.6mm]\n".join(
        f"{b[i]} & {b[i + half] if i + half < len(b) else ''}" for i in range(half)) + "\\end{tabular}"


OUT["14_idea_bfs"], OUT["14_idea_dfs"] = idea_tree("bfs"), idea_tree("dfs")
OUT["14_idea_bfs_q"], OUT["14_idea_dfs_q"] = idea_states("bfs"), idea_states("dfs")


# ---------------------------------------------------------------------- BFS
def dlab(d):
    return num(d)


def bfs_steps(g, r, cols, scale, size=None):
    items = []
    edges = [(a, b) for a, b, _ in g["edges"]]
    for i, st in enumerate(r["steps"]):
        col = {u: {"W": "gW", "G": "gG", "B": "gB"}[c] for u, c in st["color"].items()}
        es = {}
        for u, q in st["pi"].items():
            if q is not None:
                key = (q, u) if (q, u) in edges else (u, q)
                nowe = u in st["new"]
                es[key] = ("gdnow" if nowe else "gdtree") if g["directed"] else ("gnow" if nowe else "gtree")
        u = st["out"]
        if u is None:
            title, cap = "Start", f"Root {name(g['root'])}: gray, distance 0."
        else:
            title = f"Step {i}: take {name(u)} out"
            if st["new"]:
                cap = f"White neighbour{'s' if len(st['new']) > 1 else ''} {', '.join(map(name, st['new']))} go{'es' if len(st['new']) == 1 else ''} in with \\mbox{{$d={num(st['d'][st['new'][0]])}$}}."
            else:
                cap = "No white neighbour."
            cap += f" {name(u)} is black."
        body = fg.graph(g, scale, v=col, e=es, lab={v: dlab(st["d"][v]) for v in g["pos"]}, ring=[u] if u else [g["root"]], size=size)
        body += "\\par\\vspace{.6mm}" + row("Queue", st["Q"], new=st["new"] or ([g["root"]] if u is None else []), out=u)
        body += f"\\capt{{{cap}}}"
        items.append((title, body))
    return steps(cols, items)


def bfs_table(g, r):
    """The table drawn on the board: one line per step, colour / distance / parent of every vertex."""
    V = sorted(g["pos"])
    head = "Step & Out & " + " & ".join(name(v) for v in V) + " & Queue \\\\\\midrule\n"
    lines, old = [], None
    for i, st in enumerate(r["steps"]):
        cells = []
        for v in V:
            c = (st["color"][v], num(st["d"][v]), name(st["pi"][v]) if st["pi"][v] else "--")
            t = f"{c[0]}\\,{c[1]}\\,{c[2]}"
            same = old is not None and old[v] == c
            cells.append(f"\\muted{{{t}}}" if same else f"\\textbf{{{t}}}")
        old = {v: (st["color"][v], num(st["d"][v]), name(st["pi"][v]) if st["pi"][v] else "--") for v in V}
        q = "\\{" + ", ".join(map(name, st["Q"])) + "\\}"
        lines.append(f"{i} & {name(st['out']) if st['out'] else '--'} & " + " & ".join(cells) + f" & {q} \\\\\n")
    return ("{\\footnotesize\\setlength{\\tabcolsep}{2.7pt}\\begin{tabular}{@{}cc" + "c" * len(V) + "l@{}}\\toprule\n" + head + "".join(lines) +
            "\\bottomrule\\end{tabular}}")


for tag, g, sc, cols in [("1", da.BFS_1, .77, 3), ("2", da.BFS_2, .74, 3), ("3", da.G_L7, .625, 3), ("4", da.G_T5, .66, 3), ("5", da.BFS_X, .78, 3),
                         ("6", da.BFS_3, .95, 3)]:
    sp = {"s": ["w", "r"]} if tag == "2" else ({"1": ["5", "2"]} if tag == "6" else None)     # order used in class
    r = al.bfs(adj(g, sp), g["root"])
    found = [v for v in sorted((v for v in r["d"] if r["d"][v] < INF), key=lambda v: r["d"][v])]
    seen = []
    for st in r["steps"]:
        seen += st["new"]
    order = [g["root"]] + seen
    OUT[f"13_{tag}_steps"] = bfs_steps(g, r, cols, sc)
    OUT[f"13_{tag}_graph"] = fg.graph(g, sc * 1.25)
    OUT[f"13_{tag}_adj"] = adj_table(adj(g, sp))
    OUT[f"13_{tag}_table"] = bfs_table(g, r)
    OUT[f"13_{tag}_tree"] = tree_down(r["pi"], order, g["directed"], level_names=lambda d: f"$d={d}$")

# colours: one vertex in its three states
OUT["13_colors"] = pic(
    "\\node[gW,minimum size=8mm](w) at (0,0){v};\\node[gG,minimum size=8mm](g) at (3.6,0){v};\\node[gB,minimum size=8mm](b) at (7.2,0){v};\n"
    "\\draw[-{Stealth},c-now,line width=1.2pt] (w)--node[above,font=\\footnotesize]{found}(g);\\draw[-{Stealth},c-now,line width=1.2pt] (g)--node[above,font=\\footnotesize]{taken out}(b);\n"
    "\\node[below=1.2mm of w,align=center,font=\\footnotesize]{\\textbf{white}\\\\not found yet};\\node[below=1.2mm of g,align=center,font=\\footnotesize]{\\textbf{gray}\\\\waiting in the queue};"
    "\\node[below=1.2mm of b,align=center,font=\\footnotesize]{\\textbf{black}\\\\finished};\n")


# waves
def waves():
    g = da.BFS_2
    r = al.bfs(adj(g), "s")
    fills = ["c-now", "c-now!55", "c-now!28", "c-now!10"]
    v = {u: f"gv,fill={fills[r['d'][u]]}" + (",text=white" if r["d"][u] == 0 else "") for u in g["pos"]}
    return fg.graph(g, 1.05, v=v, lab={u: f"$d={r['d'][u]}$" for u in g["pos"]}, size=6.4)


OUT["13_waves"] = waves()

# graph -> matrix -> list (notebook, 26 Dec)
U = dict(pos={"A": (0, 1.7), "B": (2.2, 1.7), "C": (0, 0), "D": (2.2, 0)}, directed=False, bends={("A", "B"): 16, ("B", "A"): 16}, root=None,
         edges=[("A", "B", None), ("B", "A", None), ("A", "C", None), ("D", "A", None), ("B", "C", None), ("B", "D", None), ("C", "D", None)])
DG = dict(pos=U["pos"], directed=True, bends={("A", "B"): 14, ("B", "A"): 14, ("A", "D"): 12, ("D", "A"): 12}, root=None,
          edges=[("A", "B", None), ("B", "A", None), ("A", "C", None), ("A", "D", None), ("D", "A", None), ("C", "D", None), ("D", "B", None)])


def matrix(g, hi=None):
    V = "ABCD"
    A = [[0] * 4 for _ in V]
    for u, v, _ in g["edges"]:
        A[V.index(u)][V.index(v)] += 1
        if not g["directed"]:
            A[V.index(v)][V.index(u)] += 1
    G = fg.Grid(.52, .46)
    for i, v in enumerate(V):
        G.text(0, i + 1, v, "c-head", True)
        G.text(i + 1, 0, v, "c-head", True)
        for j in range(4):
            G.cell(i + 1, j + 1, str(A[i][j]), "c-readbg" if A[i][j] else None)
    return G.tex(), A


def lists(g):
    V = "ABCD"
    A = matrix(g)[1]
    b = []
    for i, v in enumerate(V):
        y = -i * .52
        b.append(f"\\node[draw=c-head,fill=c-soft,font=\\bfseries\\footnotesize,minimum size=4.6mm,inner sep=0pt] at (0,{y:.2f}){{{v}}};\n")
        x = 0
        for j in range(4):
            for _ in range(A[i][j]):
                b.append(f"\\draw[-{{Stealth[length=1.5mm]}},c-mute] ({x + .24:.2f},{y:.2f})--({x + .5:.2f},{y:.2f});\n")
                x += .74
                b.append(f"\\node[draw=c-read,fill=c-readbg,font=\\footnotesize,minimum size=4.6mm,inner sep=0pt] at ({x:.2f},{y:.2f}){{{V[j]}}};\n")
        b.append(f"\\draw[-{{Stealth[length=1.5mm]}},c-mute] ({x + .24:.2f},{y:.2f})--({x + .46:.2f},{y:.2f}) node[right,inner sep=1pt,font=\\scriptsize]{{null}};\n")
    return pic("".join(b))


for tag, g in (("u", U), ("d", DG)):
    OUT[f"13_rep_{tag}_graph"] = fg.graph(g, .95)
    OUT[f"13_rep_{tag}_matrix"] = matrix(g)[0]
    OUT[f"13_rep_{tag}_list"] = lists(g)


# memory: width of the levels against the depth
def levels(kind):
    b = []
    w = [1, 3, 9]
    span = 5.4
    pos = {}
    for d, k in enumerate(w):
        for i in range(k):
            pos[d, i] = ((i + .5) * span / k, -d * .85)
    on = {(2, i) for i in range(9)} if kind == "bfs" else {(0, 0), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
    for (d, i), (x, y) in pos.items():
        if d:
            px, py = pos[d - 1, i // 3]
            b.append(f"\\draw[c-line] ({x:.2f},{y:.2f})--({px:.2f},{py:.2f});\n")
    for (d, i), (x, y) in pos.items():
        b.append(f"\\node[circle,draw=c-ink,fill={'c-nowbg' if (d, i) in on else 'white'},{'draw=c-now,line width=1pt,' if (d, i) in on else ''}inner sep=0pt,minimum size=3.6mm] at ({x:.2f},{y:.2f}){{}};\n")
    return pic("".join(b))


OUT["13_mem_bfs"], OUT["13_mem_dfs"] = levels("bfs"), levels("dfs")


# ---------------------------------------------------------------------- spanning trees
def span(tree=None, bad=None, drop=None, scale=.72):
    g = da.SPAN
    es = {}
    if tree:
        es = {(a, b): "gtree" for a, b in tree}
        es.update({(a, b): "gbad,solid" for a, b in (bad or [])})
        hide = [(a, b) for a, b, _ in g["edges"] if (a, b) not in es]
        return fg.graph(g, scale, v={v: ("gW" if v == drop else "gT") for v in g["pos"]}, e=es, hide_edges=hide)
    return fg.graph(g, scale)


OUT["15_span_g"] = span()
OUT["15_span_1"] = span([("A", "B"), ("A", "E"), ("A", "C"), ("C", "D"), ("C", "F")])
OUT["15_span_2"] = span([("A", "B"), ("A", "E"), ("B", "D"), ("D", "F"), ("C", "E")])
OUT["15_span_bad1"] = span([("A", "B"), ("A", "C"), ("B", "C"), ("C", "D"), ("C", "F"), ("A", "E")], bad=[("A", "B"), ("A", "C"), ("B", "C")])
OUT["15_span_bad2"] = span([("A", "B"), ("A", "C"), ("C", "D"), ("D", "F")], drop="E")
DISJ = dict(pos={"A": (0, .8), "B": (1, 1.7), "C": (1.7, .9), "D": (1.2, 0), "E": (3, .3), "F": (3.6, 1.6), "G": (4.3, .3)}, directed=False, bends={}, root=None,
            edges=[(a, b, None) for a, b in ["AB", "BC", "AC", "AD", "CD", "EF", "FG", "EG"]])
OUT["15_span_none"] = fg.graph(DISJ, .72)

small = {(a, b): "gtree" for a, b in [("P", "Q"), ("P", "T"), ("T", "S"), ("P", "R")]}
OUT["15_small_g"] = fg.graph(da.MST_0, 1.15, weights=True)
OUT["15_small_t"] = fg.graph(da.MST_0, 1.15, v={v: "gT" for v in "PQRST"}, e=small, edef="gfade", weights=True)


# ---------------------------------------------------------------------- Kruskal
def kruskal_steps(g, cols, scale):
    V = sorted(g["pos"])
    r = al.kruskal(V, g["edges"])
    items = []
    for i, st in enumerate(r["steps"]):
        if st["done"]:
            break
        a, b, w = st["e"]
        es = {(x, y): "gtree" for x, y, _ in st["tree"]}
        inside = {x for e in st["tree"] for x in e[:2]}
        vs = {x: "gT" for x in inside}
        ws = {}
        if st["ok"]:
            es[a, b] = "gnow"
            cap = f"No cycle: \\good{{take it}}. Total {st['total']}."
            for x in (a, b):
                vs[x] = "gN"
        else:
            es[a, b] = "gbad"
            path = st["cycle"]
            cyc = "--".join(map(name, path + [path[0]]))
            cap = f"\\bad{{Leave it}}: cycle {cyc}."
            for x, y in zip(path, path[1:]):
                es[(x, y) if (x, y) in es else (y, x)] = "gtree,draw=c-bad"
        items.append((f"{i + 1}. edge {name(a)}--{name(b)}, weight {w}",
                      fg.graph(g, scale, v=vs, e=es, edef="gfade", weights=True, wsty={(a, b): "text=c-now" if st["ok"] else "text=c-bad"}) + f"\\capt{{{cap}}}"))
    return steps(cols, items), r


def edge_strip(g, r, per=9):
    """The sorted edge list; taken = green, rejected = red, not needed any more = gray."""
    b = []
    for i, st in enumerate(r["steps"]):
        a, c, w = st["e"]
        x, y = (i % per) * 1.86, -(i // per) * .62
        f, d, t = ("c-goodbg", "c-good", "c-ink") if st["ok"] else (("c-soft", "c-line", "c-mute") if st["done"] else ("c-badbg", "c-bad", "c-ink"))
        b.append(f"\\node[draw={d},fill={f},text={t},rounded corners=.5mm,minimum width=17.4mm,minimum height=5mm,inner sep=0pt,font=\\footnotesize] at ({x:.2f},{y:.2f})"
                 f"{{{name(a)}--{name(c)}\\enspace\\textbf{{{w}}}}};\n")
    return pic("".join(b))


def mst_result(g, tree, scale):
    es = {(a, b): "gtree" for a, b, _ in tree}
    return fg.graph(g, scale, v={v: "gT" for v in g["pos"]}, e=es, edef="gfade", weights=True)


for tag, g, sc in [("k1", da.MST_K, .8), ("k2", da.MST_S1, .65), ("k3", da.MST_S2, .92)]:
    s, r = kruskal_steps(g, 3, sc)
    OUT[f"15_{tag}_steps"] = s
    OUT[f"15_{tag}_graph"] = fg.graph(g, sc * 1.3, weights=True)
    OUT[f"15_{tag}_strip"] = edge_strip(g, r)
    OUT[f"15_{tag}_result"] = mst_result(g, r["tree"], sc * 1.3)


# ---------------------------------------------------------------------- Prim
def prim_steps(g, cols, scale):
    V = sorted(g["pos"])
    r = al.prim(V, g["edges"], g["root"])
    items = []
    for i, st in enumerate(r["steps"]):
        if i == 0:
            continue
        a, b, w = st["pick"]
        es = {(x, y): "gtree" for x, y, _ in st["tree"][:-1]}
        for x, y, _ in st["cut"]:
            es[x, y] = "gcut"
        es[a, b] = "gnow"
        vs = {x: "gT" for x in st["inside"]}
        vs[st["new"]] = "gN"
        ws = sorted(c[2] for c in st["cut"])
        lst = ", ".join(f"\\now{{{w}}}" if k == 0 else str(x) for k, x in enumerate(ws))
        old = a if st["new"] == b else b
        cap = f"Cut: {lst}.\\\\Take {name(old)}--{name(st['new'])}. Total {st['total']}."
        items.append((f"Step {i}: add {name(st['new'])}",
                      fg.graph(g, scale, v=vs, e=es, edef="gfade", weights=True, wsty={(a, b): "text=c-now"}) + f"\\capt{{{cap}}}"))
    return steps(cols, items), r


for tag, g, sc in [("p1", da.MST_P1, .78), ("p2", da.MST_P2, .665), ("p3", dict(da.MST_S1, root="a"), .65)]:
    s, r = prim_steps(g, 3, sc)
    OUT[f"15_{tag}_steps"] = s
    OUT[f"15_{tag}_graph"] = fg.graph(g, sc * 1.25, weights=True, v={g["root"]: "gN"})
    OUT[f"15_{tag}_result"] = mst_result(g, r["tree"], sc * 1.25)
    OUT[f"15_{tag}_order"] = r["order"][0] + "".join(f", {v}" for v in r["order"][1:])

# the cut
OUT["15_cut"] = pic(
    "\\draw[draw=c-good,fill=c-goodbg!50,line width=1pt] (0,0) ellipse (1.35 and 1.05);\\draw[draw=c-mute,fill=c-soft,line width=1pt] (4.6,0) ellipse (1.35 and 1.05);\n"
    "\\node[gT,minimum size=4mm](a) at (-.5,.45){};\\node[gT,minimum size=4mm](b) at (.55,.25){};\\node[gT,minimum size=4mm](c) at (-.1,-.45){};\\draw[gtree](a)--(b)--(c);\n"
    "\\node[gW,minimum size=4mm](d) at (4.1,.5){};\\node[gW,minimum size=4mm](e) at (5.1,.1){};\\node[gW,minimum size=4mm](f) at (4.2,-.5){};\n"
    "\\draw[gcut](b)to[bend left=12]node[gw,pos=.62]{8}(d);\\draw[gnow](b)--node[gw,pos=.62,text=c-now]{3}(f);\\draw[gcut](c)to[bend right=14]node[gw,pos=.62]{6}(f);\n"
    "\\draw[c-now,dashed,line width=1pt](2.3,1.25)--(2.3,-1.25) node[below,font=\\footnotesize]{the cut};\n"
    "\\node[font=\\footnotesize\\bfseries,text=c-good] at (0,1.35){in the tree};\\node[font=\\footnotesize\\bfseries,text=c-mute] at (4.6,1.35){not in the tree};\n")

# words of topic 14 as pictures
OUT["14_words"] = pic(
    "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n"
    "\\node[gW,minimum size=8mm](a) at (0,0){v};\\node[gG,minimum size=8mm](b) at (3.3,0){v};\\node[gB,minimum size=8mm](c) at (6.6,0){v};\n"
    "\\draw[-{Stealth},c-now,line width=1.2pt] (a)--node[above,w]{we go in}(b);\\draw[-{Stealth},c-now,line width=1.2pt] (b)--node[above,w]{we go back}(c);\n"
    "\\node[w,below=1.2mm of a]{\\textbf{white}\\\\not visited};\\node[w,below=1.2mm of b]{\\textbf{gray}\\\\open: it is in the stack};\\node[w,below=1.2mm of c]{\\textbf{black}\\\\finished};\n"
    # start / finish
    "\\node[gB,minimum size=8mm](t) at (10.7,0){v};\\node[font=\\bfseries\\large,text=c-read,anchor=west,inner sep=1pt](tt) at (11.25,0){3\\,/\\,8};\n"
    "\\node[w,text=c-name](s1) at (10.9,1.05){\\textbf{start} time:\\\\turned gray};\\node[w,text=c-name](s2) at (13.6,1.05){\\textbf{finish} time:\\\\turned black};\n"
    "\\draw[-{Stealth[length=1.5mm]},c-name] (s1.south)to[bend right=8](11.42,.24);\\draw[-{Stealth[length=1.5mm]},c-name] (s2.south)to[bend left=12](12.1,.2);\n"
    "\\node[w] at (12,-.78){read: v is open from 3 to 8};\n"
    # parent and stack
    "\\node[gT](u) at (0,-2.45){u};\\node[gT](v) at (1.7,-2.45){v};\\draw[gdtree](u)--(v);\n"
    "\\node[w,anchor=west,align=left] at (2.15,-2.45){\\textbf{parent} $\\pi(v)=u$: we came to v from u.\\\\The green edge is a \\textbf{tree edge}.};\n"
    "\\begin{scope}[shift={(10.1,-2.45)}]\\foreach \\q/\\i in {A/0,E/1,B/2}{\\node[draw=c-mute,fill=c-gray!55,font=\\bfseries\\footnotesize,minimum size=4.6mm,inner sep=0pt] at (\\i*.5,0){\\q};}"
    "\\node[draw=c-now,line width=1.1pt,fill=c-nowbg,font=\\bfseries\\footnotesize,minimum size=4.6mm,inner sep=0pt] at (1.5,0){C};"
    "\\node[w,anchor=west,align=left] at (1.9,0){\\textbf{stack}: the path from the\\\\root to C, where we stand now};\\end{scope}\n")

# words of topic 13 as pictures
W = "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n"
OUT["13_graph_words"] = pic(W +
    "\\node[gW](a) at (0,0){A};\\node[gW](b) at (1.9,0){B};\\draw[ge](a)--(b);"
    "\\node[w,text=c-name](v) at (-.1,.95){vertex (node)};\\draw[-{Stealth[length=1.5mm]},c-name](v)--(a);"
    "\\node[w,text=c-name](e) at (1.75,.95){edge (link)};\\draw[-{Stealth[length=1.5mm]},c-name](e)--(1.05,.08);\n"
    "\\node[w] at (.95,-.75){\\textbf{undirected}\\\\both ways};\n"
    "\\node[gW](c) at (4,0){A};\\node[gW](d) at (5.9,0){B};\\draw[gd](c)--(d);\\node[w] at (4.95,-.75){\\textbf{directed}\\\\only from A to B};\n"
    "\\node[gW](p) at (7.9,-.15){A};\\node[gW](q) at (9.4,-.15){B};\\node[gW](r) at (8.65,.95){C};\\draw[gdnow](p)--(q);\\draw[gdnow](q)--(r);\\draw[gdnow](r)--(p);\n"
    "\\node[w] at (8.65,-.85){\\textbf{cycle}\\\\the way comes back};\n"
    "\\node[gW](x) at (11.4,0){A};\\node[gW](y) at (12.8,0){B};\\node[gW](z) at (14.2,0){C};\\draw[gdnow](x)--(y);\\draw[gdnow](y)--(z);\n"
    "\\node[w] at (12.8,-.75){\\textbf{path} of length 2\\\\length = number of edges};\n")
OUT["13_words"] = pic(W +
    "\\node[gW,minimum size=8mm](a) at (0,0){v};\\node[gG,minimum size=8mm](b) at (3.3,0){v};\\node[gB,minimum size=8mm](c) at (6.6,0){v};\n"
    "\\draw[-{Stealth},c-now,line width=1.2pt] (a)--node[above,w]{found}(b);\\draw[-{Stealth},c-now,line width=1.2pt] (b)--node[above,w]{taken out}(c);\n"
    "\\node[w,below=1.2mm of a]{\\textbf{white}\\\\not found yet};\\node[w,below=1.2mm of b]{\\textbf{gray}\\\\waits in the queue};\\node[w,below=1.2mm of c]{\\textbf{black}\\\\finished};\n"
    "\\node[gT](r) at (9.6,.1){s};\\node[gT](m) at (11.2,.1){u};\\node[gT](v) at (12.8,.1){v};\\draw[gdtree](r)--(m);\\draw[gdtree](m)--(v);\n"
    "\\node[gl,above=.6mm of r]{0};\\node[gl,above=.6mm of m]{1};\\node[gl,above=.6mm of v]{2};\n"
    "\\node[w,anchor=north,align=left] at (11.3,-.35){\\textbf{distance} $d(v)=2$: two edges from the root s\\\\\\textbf{parent} $\\pi(v)=u$: we found v from u};\n"
    "\\begin{scope}[shift={(.2,-2.6)}]\\foreach \\q/\\i in {B/0,D/1,E/2}{\\node[draw=c-mute,fill=c-gray!55,font=\\bfseries\\footnotesize,minimum size=4.6mm,inner sep=0pt] at (\\i*.5,0){\\q};}"
    "\\draw[-{Stealth[length=1.6mm]},c-now,line width=1pt](-.3,0)--(-.85,0);\\draw[-{Stealth[length=1.6mm]},c-now,line width=1pt](1.85,0)--(1.3,0);"
    "\\node[w,anchor=west,align=left] at (2.05,0){\\textbf{queue} $Q$: in at the back, out at the front.\\\\First in, first out (FIFO).};\\end{scope}\n"
    "\\node[gW](i) at (9.6,-2.6){v};\\node[gl,right=.6mm of i,font=\\bfseries](ii){$\\infty$};\\node[w,anchor=west,align=left] at (10.55,-2.6){$d(v)=\\infty$ means:\\\\v is \\textbf{not reached yet}};\n")


def back_path(g, r, goal, scale):
    """Shortest way: follow the parents back from the goal."""
    edges = [(a, b) for a, b, _ in g["edges"]]
    es, vs, v = {}, {goal: "gN"}, goal
    while r["pi"][v]:
        q = r["pi"][v]
        es[(q, v) if (q, v) in edges else (v, q)] = "gdnow" if g["directed"] else "gnow"
        vs[q] = "gN"
        v = q
    return fg.graph(g, scale, v=vs, e=es, edef="gdfade" if g["directed"] else "gfade", lab={u: dlab(r["d"][u]) for u in g["pos"]})


OUT["13_1_path"] = back_path(da.BFS_1, al.bfs(adj(da.BFS_1), "A"), "H", .85)
OUT["13_2_path"] = back_path(da.BFS_2, al.bfs(adj(da.BFS_2, {"s": ["w", "r"]}), "s"), "y", .85)
