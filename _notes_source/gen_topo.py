"""Step pictures for topic 17 (topological sort)."""
import algos as al
import data as da
import figs as fg
import gen_graphs as gg
from figs import name, pic, row, steps

OUT = {}
W = "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n"
BOX = "rectangle,rounded corners=.8mm,minimum width=6mm,minimum height=4.8mm,inner xsep=.9mm,inner ysep=0pt,font=\\bfseries\\scriptsize,align=center"


def listed(xs):
    """a, b and c"""
    xs = list(map(name, xs))
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def adj(g, order=None):
    return al.adjacency(order or sorted(g["pos"]), g["edges"], g["directed"])


# ---------------------------------------------------------------------- graphs with words in the boxes
def word_graph(g, sx=1.0, sy=.92, v=None, e=None, second=None, badge=None, ring=(), edef="gd"):
    """second = small second line in the box (times), badge = small number at the corner (arrows that come in)."""
    v, e = v or {}, e or {}
    b = []
    for a, (x, y) in g["pos"].items():
        txt = a + (f"\\\\[-.6mm]{{\\normalfont\\scriptsize {second.get(a, '')}\\strut}}" if second is not None else "")
        h = ",minimum height=7.6mm" if second is not None else ""
        b.append(f"\\node[{v.get(a, 'gW')},{BOX}{h}](n{a}) at ({x * sx:.3f},{y * sy:.3f}){{{txt}}};\n")
    for a, c, _ in g["edges"]:
        b.append(f"\\draw[{e.get((a, c), edef)}] (n{a}) -- (n{c});\n")
    for a in ring:
        b.append(f"\\node[draw=c-now,line width=1.4pt,rounded corners=1.2mm,fit=(n{a}),inner sep=.7mm] {{}};\n")
    for a, (t, col) in (badge or {}).items():
        b.append(f"\\node[circle,draw={col},fill=white,line width=.7pt,text={col},font=\\bfseries\\scriptsize,inner sep=0pt,minimum size=3.5mm] at ([xshift=-.4mm,yshift=.4mm]n{a}.north west){{{t}}};\n")
    return pic("".join(b))


def word_row(label, items, new=(), top=False):
    b, x = [f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-mute] at (-.08,0){{{label}}};\n"], 0.0
    if not items:
        b.append("\\node[anchor=west,font=\\footnotesize\\itshape,text=c-mute,inner sep=1pt] at (0,0){empty};\n")
    for i, q in enumerate(items):
        w = .2 + .145 * len(q)
        hot = q in new or (top and i == len(items) - 1)
        b.append(f"\\node[{'draw=c-now,line width=1.1pt,fill=c-nowbg' if hot else 'draw=c-mute,fill=c-gray!55'},font=\\scriptsize\\bfseries,minimum width={w * 10 - .4:.1f}mm,minimum height=4mm,inner sep=0pt] at ({x + w / 2:.3f},0){{{q}}};\n")
        x += w
    return pic("".join(b), "baseline=-0.6mm")


def word_list(items, new=()):
    """The finished list as text, because nine words do not fit into one row of a panel."""
    if not items:
        return "\\muted{\\textbf{List}\\enspace\\textit{empty}}"
    return "\\muted{\\textbf{List}}\\enspace " + ", ".join(f"\\now{{{q}}}" if q in new else q for q in items)


# ---------------------------------------------------------------------- everything in one line
def line_up(g, order, dx=1.35, words=False, under=None, lift=30):
    """The vertices next to each other; every arrow must point to the right."""
    b = []
    at = {v: i for i, v in enumerate(order)}
    for v in order:
        sty = f"gT,{BOX}" if words else "gT"
        b.append(f"\\node[{sty}](n{v}) at ({at[v] * dx:.3f},0){{{name(v)}}};\n")
        if under:
            b.append(f"\\node[gl,below=1.6mm of n{v}]{{{under[v]}}};\n")
    far = sorted((e for e in g["edges"] if at[e[1]] - at[e[0]] > 1), key=lambda e: at[e[1]] - at[e[0]])
    for a, c, _ in g["edges"]:
        d = at[c] - at[a]
        if d == 1:
            b.append(f"\\draw[gdtree] (n{a}) -- (n{c});\n")
        else:
            up = under is not None or far.index((a, c, _)) % 2 == 0
            s = "" if up else "-"
            b.append(f"\\draw[gdtree,line width=1.2pt] (n{a}.{'north' if up else 'south'}) to[out={s}{lift + 14},in={s}{180 - lift - 14},looseness={.95 if d > 3 else 1.05}] (n{c}.{'north' if up else 'south'});\n")
    return pic("".join(b))


# ---------------------------------------------------------------------- taking away vertices without incoming arrows
def kahn_steps(g, scale=None, words=False, order=None, start="Start: count the arrows that come in"):
    r = al.kahn(adj(g, order))
    a = adj(g, order)
    items = []
    old = r["steps"][0]["into"]
    for i, st in enumerate(r["steps"]):
        u = st["out"]
        gone = st["order"][:-1] if u else []
        vs, es, num_ = {}, {}, {}
        for v in g["pos"]:
            hot = u is not None and st["into"][v] != old[v]
            if v in gone:
                vs[v] = "gR"
            elif v == u:
                vs[v] = "gN"
            else:
                vs[v] = "gG" if v in st["ready"] else "gW"
                num_[v] = (st["into"][v], "c-now" if hot else "c-read")
        for x, y, _ in g["edges"]:
            es[x, y] = "gdnow" if x == u else ("gd,draw=c-line,dashed" if x in gone else "gd")
        if u is None:
            title = start
            cap = f"{listed(st['ready'])} {'have' if len(st['ready']) > 1 else 'has'} 0: ready."
        else:
            title = f"Step {i}: take {name(u)}"
            ch = [f"\\mbox{{{name(v)}: {old[v]}$\\,\\to\\,${st['into'][v]}}}" for v in dict.fromkeys(a[u])]
            cap = (", ".join(ch) + ".") if ch else "No arrow goes out."
            if st["new"]:
                cap += f" \\now{{{listed(st['new'])}}} {'are' if len(st['new']) > 1 else 'is'} ready."
        if words:
            body = word_graph(g, v=vs, e=es, badge=num_)
            body += "\\par\\vspace{.6mm}" + f"{{\\footnotesize {word_list(st['order'], [u])}\\par}}"
        else:
            lab = {v: (f"\\now{{{t}}}" if c == "c-now" else str(t)) for v, (t, c) in num_.items()}
            body = fg.graph(g, scale, v=vs, e=es, lab=lab)
            body += "\\par\\vspace{.6mm}" + row("Ready", st["ready"], new=st["new"]) + "\\par\\vspace{.8mm}" + row("List", st["order"], new=[u] if u else [])
        items.append((title, body + f"\\capt{{{cap}}}"))
        old = st["into"]
    return items, r


# ---------------------------------------------------------------------- 17.1 and 17.2: seven tasks
T1 = al.topo_dfs(adj(da.TOPO_1), sorted(da.TOPO_1["pos"]))
SC = .83
OUT["17_1_graph"] = fg.graph(da.TOPO_1, SC * 1.25)
OUT["17_1_adj"] = gg.adj_table(adj(da.TOPO_1))
OUT["17_1_steps"] = gg.dfs_steps(da.TOPO_1, T1, 3, SC, topo=True)
OUT["17_1_line"] = line_up(da.TOPO_1, T1["order"], under={v: f"{T1['start'][v]}/{T1['end'][v]}" for v in T1["order"]})
OUT["17_1_order"] = ", ".join(T1["order"])
k_items, K1 = kahn_steps(da.TOPO_1, SC)
OUT["17_2_steps"] = steps(3, k_items)
OUT["17_2_line"] = line_up(da.TOPO_1, K1["order"])
OUT["17_2_order"] = ", ".join(K1["order"])
OUT["17_card"] = line_up(da.TOPO_1, T1["order"], dx=1.2)

# ---------------------------------------------------------------------- 17.3 and 17.4: getting dressed
OUT["17_c_graph"] = word_graph(da.TOPO_C, 1.35, 1.0)
c_items, KC = kahn_steps(da.TOPO_C, words=True, order=list(da.TOPO_C["pos"]))
OUT["17_3_steps"] = steps(3, c_items)
OUT["17_3_line"] = line_up(da.TOPO_C, KC["order"], dx=1.93, words=True)
OUT["17_3_order"] = ", ".join(KC["order"])
TC = al.topo_dfs(adj(da.TOPO_C, da.TOPO_C_ORDER), da.TOPO_C_ORDER)
OUT["17_4_line"] = line_up(da.TOPO_C, TC["order"], dx=1.93, words=True, under={v: f"{TC['start'][v]}/{TC['end'][v]}" for v in TC["order"]})
OUT["17_4_order"] = ", ".join(TC["order"])
OUT["17_idea_line"] = line_up(da.TOPO_C, TC["order"], dx=1.93, words=True)


def word_dfs_steps(g, r, cols=3):
    items = []
    for st in r["steps"]:
        v, p = st["v"], st["pi"][st["v"]]
        col = {u: {"W": "gW", "G": "gG", "B": "gB"}[c] for u, c in st["color"].items()}
        es = {(q, u): "gdtree" for u, q in st["pi"].items() if q is not None and st["color"][u] != "W"}
        if st["kind"] == "start":
            title = f"Time {st['t']}: {v} starts"
            if p is None:
                cap = f"{v} is white: new tree." if st["t"] > 1 else f"Start at {v}."
            else:
                es[p, v] = "gdnow"
                cap = f"{p} $\\rightarrow$ {v}: white, go in."
        else:
            title = f"Time {st['t']}: {v} ends"
            cap = f"\\now{{{v}}} goes to the front of the list."
        done = sorted(st["end"], key=st["end"].get, reverse=True)
        body = word_graph(g, 1.0, 1.2, v=col, e=es, second={u: gg.times(st, u) for u in g["pos"]}, ring=[v])
        body += "\\par\\vspace{.6mm}" + word_row("Stack", st["stack"], top=True)
        body += f"\\capt{{{cap}}}\\capt{{{word_list(done, [v] if st['kind'] == 'end' else [])}}}"
        items.append((title, body))
    return steps(cols, items)


OUT["17_4_steps"] = word_dfs_steps(da.TOPO_C, TC)

# ---------------------------------------------------------------------- 17.5: a graph with a cycle
CY = da.DFS_S1
RED = [("v", "y"), ("y", "x"), ("x", "v")]
OUT["17_5_graph"] = fg.graph(CY, 1.0)
r = al.dfs(adj(CY), sorted(CY["pos"]), 1)
cut = dict(r, steps=[q for q in r["steps"] if q["t"] <= 4])
last = cut["steps"][-1]
stop = fg.graph(CY, .85, v={u: {"W": "gW", "G": "gG", "B": "gB"}[c] for u, c in last["color"].items()},
                e={("u", "v"): "gdtree", ("v", "y"): "gdtree,draw=c-bad", ("y", "x"): "gdtree,draw=c-bad", ("x", "v"): "gdnow,draw=c-bad"},
                lab={u: gg.times(last, u) for u in CY["pos"]}, ring=["x"])
stop += "\\par\\vspace{.6mm}" + row("Stack", last["stack"], top=True) + "\\capt{x $\\rightarrow$ v: v is \\textbf{gray}, it is still open. \\bad{Cycle:} v, y, x, v.}"
five = gg.dfs_steps(CY, cut, 3, .85)
OUT["17_5_dfs"] = five.replace("\\end{steps}", f"\\step{{x looks at v}}{{{stop}}}\n\\end{{steps}}")
k5, K5 = kahn_steps(CY, .66, start="Start: count")
end = fg.graph(CY, .66, v={"u": "gR", "w": "gR", **{q: "gv,fill=c-badbg,draw=c-bad" for q in "vxyz"}},
               e={**{(a, b): "gd,draw=c-line,dashed" for a, b, _ in CY["edges"] if a in "uw"}, **{q: "gdtree,draw=c-bad" for q in RED + [("z", "z")]}},
               lab={q: f"\\bad{{{K5['steps'][-1]['into'][q]}}}" for q in "vxyz"})
end += "\\par\\vspace{.6mm}" + row("Ready", []) + "\\par\\vspace{.8mm}" + row("List", K5["order"]) + "\\capt{Nobody is ready, but 4 vertices are left. \\bad{There is a cycle.}}"
OUT["17_5_kahn"] = steps(4, k5 + [("Stop", end)])


# ---------------------------------------------------------------------- 17.6: all orders
def all_orders_tree(g, dx=1.35, dy=.62):
    orders = ["".join(q) for q in al.all_orders(adj(g))]
    pre = sorted({q[:i] for q in orders for i in range(len(q) + 1)}, key=lambda p: (len(p), p))
    y = {}
    for i, q in enumerate(orders):
        y[q] = -i * dy
    for p in reversed(pre):
        if p not in y:
            kids = [q for q in pre if len(q) == len(p) + 1 and q.startswith(p)]
            y[p] = sum(y[q] for q in kids) / len(kids)
    b = []
    for p in pre:
        at = f"({len(p) * dx:.2f},{y[p]:.2f})"
        b.append(f"\\node[gT](m{p}e) at {at}{{{p[-1]}}};\n" if p else f"\\node[w,draw=c-mute,fill=c-soft,rounded corners=.6mm,inner sep=1.2mm](m{p}e) at {at}{{start}};\n")
        if len(p) == len(g["pos"]):
            b.append(f"\\node[w,anchor=west] at ({(len(p) + .35) * dx:.2f},{y[p]:.2f}){{{', '.join(p)}}};\n")
    for p in pre[1:]:
        b.append(f"\\draw[gdtree,line width=1.2pt] (m{p[:-1]}e) -- (m{p}e);\n")
    return pic(W + "".join(b)), orders


OUT["17_6_graph"] = fg.graph(da.TOPO_N, 1.0)
OUT["17_6_tree"], ORD = all_orders_tree(da.TOPO_N)
assert len(ORD) == 5

# ---------------------------------------------------------------------- words, and why DFS works
OUT["17_dag"] = pic(W + "\\node[gT](a) at (0,0){A};\\node[gT](b) at (1.5,.9){B};\\node[gT](c) at (3,0){C};\\draw[gdtree](a)--(b);\\draw[gdtree](b)--(c);\\draw[gdtree](a)--(c);\n")
OUT["17_cycle"] = pic(W + "\\node[gv,fill=c-badbg,draw=c-bad](a) at (0,0){A};\\node[gv,fill=c-badbg,draw=c-bad](b) at (1.5,.9){B};\\node[gv,fill=c-badbg,draw=c-bad](c) at (3,0){C};"
                      "\\draw[gdtree,draw=c-bad](a)--(b);\\draw[gdtree,draw=c-bad](b)--(c);\\draw[gdtree,draw=c-bad](c)--(a);\n")
OUT["17_indeg"] = pic(W + "\\node[gW](a) at (0,.9){A};\\node[gW](b) at (0,0){B};\\node[gN](c) at (1.7,.45){C};\\node[gW](d) at (3.2,.45){D};"
                      "\\draw[gdnow](a)--(c);\\draw[gdnow](b)--(c);\\draw[gd](c)--(d);\\node[gl,above=1.1mm of c,text=c-now]{2};\\node[gl,above=1.1mm of a]{0};\\node[gl,above=1.1mm of d]{1};\\node[gl,below=1.1mm of b]{0};\n")


def bars(rows, T, unit=.62):
    b = [W]
    for x0, x1, y, t, st in rows:
        col = {"n": "c-now", "g": "c-good"}[st]
        b.append(f"\\draw[draw={col},fill={col}bg,line width=.9pt,rounded corners=.4mm] ({x0 * unit:.2f},{y - .19:.2f}) rectangle ({x1 * unit:.2f},{y + .19:.2f});\\node[w] at ({(x0 + x1) / 2 * unit:.2f},{y:.2f}){{\\textbf{{{t}}}}};\n")
        b.append(f"\\draw[{col},dashed,line width=.8pt] ({x1 * unit:.2f},{y - .19:.2f})--({x1 * unit:.2f},-1.05);\n")
    b.append(f"\\draw[-{{Stealth}},c-mute,line width=.7pt] (-.15,-1.05)--({T * unit:.2f},-1.05) node[right,font=\\scriptsize]{{time}};\n")
    return pic("".join(b))


OUT["17_why_1"] = bars([(0, 7, 0, "u", "n"), (2, 5, -.55, "v", "g")], 8.2)
OUT["17_why_2"] = bars([(3.6, 7, 0, "u", "n"), (0, 2.8, 0, "v", "g")], 8.2)
