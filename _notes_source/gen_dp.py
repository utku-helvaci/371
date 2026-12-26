"""Step pictures for the dynamic programming topics: 07 coin row, 08 matrix chain, 09 LCS, 10 knapsack, 11 rod cutting."""
import algos as al
import data as da
import figs as fg
from figs import pic, steps

OUT = {}
W = "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n"
CIRC = "circle,line width=.8pt,inner sep=0pt,font=\\bfseries\\footnotesize"


# ====================================================================== 07 Fibonacci
FILL = {5: "white", 4: "k4", 3: "k1", 2: "k5", 1: "k2", 0: "c-soft"}


def fib_tree(n=5, dx=1.02, dy=1.0):
    b, nxt, cnt = [], [0.0], {}

    def walk(k, d):
        cnt[k] = cnt.get(k, 0) + 1
        me = f"q{d}_{len(b)}_{k}"
        if k < 2:
            x = nxt[0]
            nxt[0] += 1
            kids = []
        else:
            kids = [walk(k - 1, d + 1), walk(k - 2, d + 1)]
            x = (kids[0][1] + kids[1][1]) / 2
        b.append(f"\\node[draw=c-ink,line width=.6pt,fill={FILL[k]},rounded corners=1mm,font=\\footnotesize\\bfseries,minimum width=8.4mm,minimum height=5mm,inner sep=0pt]({me}) at ({x * dx:.2f},{-d * dy:.2f}){{f({k})}};\n")
        for name, _ in kids:
            b.append(f"\\draw[ge] ({me})--({name});\n")
        return me, x

    walk(n, 0)
    return pic("".join(b)), cnt


tree, FIBCOUNT = fib_tree()
OUT["07_fib_tree"] = tree
assert FIBCOUNT == {5: 1, 4: 1, 3: 2, 2: 3, 1: 5, 0: 3}


def fib_table(n=5):
    F = [0, 1]
    for _ in range(n - 1):
        F.append(F[-1] + F[-2])
    G = fg.Grid(1.25, .62, "\\small")
    for i, f in enumerate(F):
        G.cell(1, i, str(f), "c-readbg" if i in (n - 1, n - 2) else ("c-nowbg" if i == n else None), None, True)
        G.text(2, i, f"f({i})", "c-mute", font="\\footnotesize")
    G.raw(f"\\draw[-{{Stealth}},c-read,line width=1.1pt] {G.xy(.42, n - 2)} to[bend left=42] {G.xy(.42, n, dx=-.12)};\n")
    G.raw(f"\\draw[-{{Stealth}},c-read,line width=1.1pt] {G.xy(.42, n - 1)} to[bend left=42] {G.xy(.42, n, dx=.08)};\n")
    return G.tex()


OUT["07_fib_table"] = fib_table()


# ====================================================================== 07 coin row
def coin(x, y, val, style="plain", r=.25, extra=""):
    st = {"plain": "draw=c-mute,fill=c-soft", "now": "draw=c-now,fill=c-nowbg,line width=1.4pt", "take": "draw=c-good,fill=c-goodbg,line width=1.3pt",
          "off": "draw=c-line,fill=white,text=c-gray", "bad": "draw=c-bad,fill=c-badbg,line width=1.2pt"}[style]
    return f"\\node[{CIRC},{st},minimum size={2 * r:.2f}cm{extra}] at ({x:.2f},{y:.2f}){{{val}}};\n"


def coins_idea():
    c = da.COIN_S2                                         # 5 1 2 10 6 2
    rows = [("allowed", {0, 3, 5}, "take", "5+10+2=\\mathbf{17}"), ("allowed", {1, 4}, "take", "1+6=7"), ("not allowed: neighbours", {3, 4}, "bad", "")]
    b = [W]
    for r, (txt, S, sty, s) in enumerate(rows):
        y = -r * .82
        for i, v in enumerate(c):
            b.append(coin(i * .82, y, v, sty if i in S else "plain", .29))
        b.append(f"\\node[w,anchor=west,text={'c-good' if sty == 'take' else 'c-bad'}] at (4.75,{y:.2f}){{\\textbf{{{txt}}}}};\n")
        if s:
            b.append(f"\\node[w,anchor=west] at (6.3,{y:.2f}){{${s}$}};\n")
    return pic("".join(b))


OUT["07_idea"] = coins_idea()


def choice_pic():
    """The last coin k: leave it or take it."""
    b = [W]
    for col, (head, c) in enumerate((("leave coin $k$", "c-read"), ("take coin $k$", "c-good"))):
        x0 = col * 8.3
        b.append(f"\\node[w,text={c}] at ({x0 + 1.55:.2f},.75){{\\textbf{{{head}}}}};\n")
        for i, t in enumerate(["1", "2", "$\\cdots$", "$k{-}2$", "$k{-}1$", "$k$"]):
            sty = "plain"
            if i == 5:
                sty = "off" if col == 0 else "take"
            if i == 4 and col == 1:
                sty = "bad"
            b.append(coin(x0 + i * 1.03, 0, t, sty, .36, ",font=\\footnotesize"))
        end = 4 if col == 0 else 3
        b.append(f"\\draw[decorate,decoration={{brace,mirror,amplitude=1.6mm}},{c},line width=1pt] ({x0 - .35:.2f},-.5)--({x0 + end * 1.03 + .35:.2f},-.5);\n")
        b.append(f"\\node[w,anchor=north,text={c}] at ({x0 + end * 1.03 / 2:.2f},-.75){{best of these: $F[k-{1 if col == 0 else 2}]$}};\n")
        if col == 1:
            b.append(f"\\draw[c-bad,line width=1.4pt] ({x0 + 4.12 - .27:.2f},-.27)--({x0 + 4.12 + .27:.2f},.27);\\node[w,text=c-bad] at ({x0 + 4.12:.2f},.55){{forbidden}};\n")
            b.append(f"\\node[w,anchor=north,text=c-good] at ({x0 + 5.15:.2f},-.5){{$+\\,C_k$}};\n")
    return pic("".join(b))


OUT["07_choice"] = choice_pic()


def coin_steps(coins, cols=2, cw=.665):
    gap = "\\quad" if cols < 3 else "\\\\"                    # narrow panels: the caption gets two lines
    r, n, items = al.coin_row(coins), len(coins), []
    for st in r["steps"]:
        k = st["k"]
        G = fg.Grid(cw, .5)
        yC, yF, yB = 1, 2.75, 3.75
        G.text(0, -1.0, "$k$", "c-mute")
        G.text(yC, -1.0, "coin", "c-mute")
        G.text(yF, -1.0, "$F$", "c-head", True)
        G.text(yB, -1.0, "$B$", "c-head", True)
        for i in range(n + 1):
            G.text(0, i, str(i), "c-mute", font="\\scriptsize")
            if i:
                G.raw(coin(i * cw, -yC * .5, coins[i - 1], "now" if i == k else ("plain" if i < k else "off"), .245, ",font=\\bfseries\\scriptsize"))
            f = str(r["F"][i]) if i <= k else ""
            G.cell(yF, i, f, "c-nowbg" if i == k else ("c-readbg" if i in (k - 1, k - 2) else ("c-soft" if i < k else None)), None, i >= k - 2)
            G.cell(yB, i, "" if i == 0 or i > k else str(r["B"][i]), "c-nowbg" if i == k else ("c-soft" if 0 < i < k else None), None, i == k)
        take = r["B"][k] == 1
        g, m = "c-good", "c-gray"
        if k >= 2:
            G.raw(f"\\draw[-{{Stealth[length=1.8mm]}},{g if take else m},line width={1.4 if take else .9}pt] {G.xy(yF - .5, k - 2)} to[bend left=38] {G.xy(yF - .5, k, dx=-.05)};\n")
        G.raw(f"\\draw[-{{Stealth[length=1.8mm]}},{m if take else g},line width={.9 if take else 1.4}pt] {G.xy(yF - .5, k - 1)} to[bend left=30] {G.xy(yF - .5, k, dx=-.2)};\n")
        lv, tk = f"leave: \\rd{{{st['leave']}}}", f"take: {st['coin']}+\\rd{{{st['before']}}}={st['take']}"
        cap = f"{lv}\\quad {tk}{gap}$\\rightarrow$ " + (f"\\good{{take}}, $F[{k}]={r['F'][k]}$" if take else f"\\good{{leave}}, $F[{k}]={r['F'][k]}$")
        items.append((f"$k={k}$: coin {st['coin']}", G.tex() + f"\\capt{{{cap}}}"))
    return steps(cols, items)


def coin_table(coins, cw=None, calc=True):
    r, n = al.coin_row(coins), len(coins)
    cw = cw or min(1.15, 14.2 / (n + 1))
    G = fg.Grid(cw, .56)
    lab = ["$k$", "coin $C_k$", "leave: $F[k-1]$", "take: $C_k+F[k-2]$", "$F[k]$ = bigger one", "$B[k]$"]
    for i, t in enumerate(lab):
        G.raw(f"\\node[anchor=east,font=\\footnotesize{chr(92) + 'bfseries' if i >= 4 else ''},text={'c-head' if i >= 4 else 'c-mute'}] at ({-.62 * cw:.2f},{-i * .56:.2f}){{{t}}};\n")
    for i in range(n + 1):
        G.text(0, i, str(i), "c-mute", font="\\footnotesize")
        if i:
            st = r["steps"][i - 1]
            G.raw(coin(i * cw, -.56, coins[i - 1], "take" if i in r["chosen"] else "plain", .25))
            t = r["B"][i] == 1
            G.cell(2, i, str(st["leave"]), None if t else "c-goodbg", "c-mute" if t else None, not t)
            G.cell(3, i, str(st["take"]), "c-goodbg" if t else None, None if t else "c-mute", t)
        G.cell(4, i, str(r["F"][i]), "c-soft", None, True)
        G.cell(5, i, "" if i == 0 else str(r["B"][i]), "c-goodbg" if i in r["chosen"] else None, None, i in r["chosen"])
    y = 5.55
    for k, what, _, c in r["trace"]:
        to = k - 2 if what == "take" else k - 1
        col = "c-good" if what == "take" else "c-mute"
        G.raw(f"\\draw[-{{Stealth[length=1.9mm]}},{col},line width={1.4 if what == 'take' else .9}pt] {G.xy(y, k, dx=-.08)} to[bend left={35 if what == 'take' else 45}] {G.xy(y, max(to, 0), dx=.08)};\n")
    G.raw(f"\\node[font=\\scriptsize\\bfseries,text=c-now] at {G.xy(6.35, n, dx=.1)}{{start here}};\n")
    return G.tex()


for tag, coins, cols, cw in [("b1", da.COIN_1, 2, .665), ("b2", da.COIN_2, 2, .64), ("s1", da.COIN_S1, 3, .665), ("s2", da.COIN_S2, 3, .665), ("bk", da.COIN_B, 3, .59)]:
    OUT[f"07_{tag}_steps"] = coin_steps(coins, cols, cw)
    OUT[f"07_{tag}_table"] = coin_table(coins)


# ====================================================================== 08 matrix chain
def rect(x, y, w, h, label, fill, left="", top="", scale=1.0):
    """Matrix as a rectangle: h = rows, w = columns."""
    s = f"\\draw[draw=c-ink,line width=.8pt,fill={fill}] ({x:.2f},{y - h / 2:.2f}) rectangle ({x + w:.2f},{y + h / 2:.2f});\n"
    s += f"\\node[font=\\bfseries\\small] at ({x + w / 2:.2f},{y:.2f}){{{label}}};\n"
    if left:
        s += f"\\node[font=\\scriptsize,anchor=east,inner sep=1.5pt,text=c-mute] at ({x:.2f},{y:.2f}){{{left}}};\n"
    if top:
        s += f"\\node[font=\\scriptsize,anchor=south,inner sep=1.5pt,text=c-mute] at ({x + w / 2:.2f},{y + h / 2:.2f}){{{top}}};\n"
    return s


OUT["08_two"] = pic(W +
    rect(0, 0, 1.6, 1.0, "$A$", "k1", "$p$", "$q$") + "\\node at (2.05,0){$\\times$};" + rect(2.75, 0, 1.1, 1.6, "$B$", "k2", "$q$", "$r$") +
    "\\node at (4.35,0){$=$};" + rect(5.05, 0, 1.1, 1.0, "$AB$", "k3", "$p$", "$r$") +
    "\\node[w,anchor=west,align=left] at (7,.35){Every box of $AB$ needs $q$ multiplications.};"
    "\\node[w,anchor=west,align=left] at (7,-.1){There are $p\\cdot r$ boxes.};\\node[w,anchor=west,align=left,text=c-name] at (7,-.6){\\textbf{Cost} $=\\;p\\cdot q\\cdot r$};\n")


def two_ways():
    """The slide example: A 10x100, B 100x5, C 5x50."""
    b = [W]
    H = lambda v: {10: .5, 100: 1.5, 5: .3, 50: 1.0}[v]
    for row, good in ((0, True), (1, False)):
        y = -row * 2.15
        col = "c-good" if good else "c-bad"
        b.append(f"\\node[w,anchor=west,text={col},font=\\small] at (-2.1,{y:.2f}){{\\textbf{{{'$(A\\,B)\\,C$' if good else '$A\\,(B\\,C)$'}}}}};\n")
        if good:
            b += [rect(.4, y, 1.5, .5, "A", "k1", "10", "100"), rect(2.6, y, .3, 1.5, "B", "k2", "", "5"), f"\\node at (3.35,{y}){{$\\rightarrow$}};",
                  rect(4.1, y, .3, .5, "", "k3", "10", "5"), f"\\node at (4.75,{y}){{$\\times$}};", rect(5.35, y, 1.0, .3, "C", "k4", "5", "50"),
                  f"\\node at (6.8,{y}){{$\\rightarrow$}};", rect(7.55, y, 1.0, .5, "", "k6", "10", "50")]
            t = "10\\cdot100\\cdot5\\;+\\;10\\cdot5\\cdot50$\\\\$=5000+2500=\\mathbf{7\\,500}"
        else:
            b += [rect(.4, y, .3, 1.5, "B", "k2", "100", "5"), rect(1.35, y, 1.0, .3, "C", "k4", "5", "50"), f"\\node at (2.8,{y}){{$\\rightarrow$}};",
                  rect(3.45, y, 1.5, .5, "A", "k1", "10", "100"), f"\\node at (5.3,{y}){{$\\times$}};", rect(5.95, y, 1.0, 1.5, "", "k3", "100", "50"),
                  f"\\node at (7.3,{y}){{$\\rightarrow$}};", rect(7.85, y, 1.0, .5, "", "k6", "10", "50")]
            t = "100\\cdot5\\cdot50\\;+\\;10\\cdot100\\cdot50$\\\\$=25000+50000=\\mathbf{75\\,000}"
        b.append(f"\\node[w,anchor=west,align=left,font=\\small,text={col}] at (9.5,{y:.2f}){{${t}$}};\n")
    return pic("".join(b))


OUT["08_two_ways"] = two_ways()


def posts(p, i=None, j=None, k=None, dx=1.55, h=.55):
    """The numbers p0..pn stand like posts, the matrices hang between them."""
    n, b = len(p) - 1, [W]
    for a in range(1, n + 1):
        on = i is None or i <= a <= j
        fill = "c-soft" if not on else ("k1" if k is None or a <= k else "k2")
        b.append(f"\\draw[draw={'c-mute' if on else 'c-line'},fill={fill},line width=.6pt] ({(a - 1) * dx + .2:.2f},{-h / 2}) rectangle ({a * dx - .2:.2f},{h / 2});\n")
        b.append(f"\\node[font=\\bfseries\\small,text={'c-ink' if on else 'c-gray'}] at ({(a - .5) * dx:.2f},0){{$A_{{{a}}}$}};\n")
    for q in range(n + 1):
        on = i is None or q in (i - 1, j, k)
        c = "c-name" if i is not None and on else ("c-ink" if i is None else "c-gray")
        b.append(f"\\draw[{c},line width={1.6 if i is not None and on else .9}pt] ({q * dx:.2f},-.42)--({q * dx:.2f},.42);\n")
        b.append(f"\\node[font={'\\bfseries' if on else ''}\\small,text={c},anchor=south] at ({q * dx:.2f},.42){{{p[q]}}};\n")
        b.append(f"\\node[font=\\scriptsize,text={c},anchor=north] at ({q * dx:.2f},-.42){{$p_{{{q}}}$}};\n")
    return pic("".join(b))


OUT["08_posts"] = posts(da.MC_1, dx=2.0)
OUT["08_posts_split"] = posts(da.MC_1, 1, 4, 2, dx=2.0)


def cand_lines(mc, ij, cols=3):
    i, j = ij
    p, rows = mc["p"], []
    best = mc["M"][ij]
    first = True
    for idx, c in enumerate(mc["cand"][ij]):
        k = c["k"]
        win = c["total"] == best and first
        if win:
            first = False
        calc = f"{c['left']}+{c['right']}+{p[i - 1]}{{\\cdot}}{p[k]}{{\\cdot}}{p[j]}"
        tot = f"\\mathbf{{{c['total']}}}" if win else str(c["total"])
        rows.append(f"\\rowcolor{{k{idx + 1}}}$k={k}$ & ${calc}$ & $={tot}$" + (" \\good{\\checkmark}" if win else ""))
    wide = max(len(r) for r in rows) > 88                      # five-digit numbers: a little less space around + and =
    sp = ".6mm", ".9mm", ".5mm", ".6mm"
    a = sp if wide else ("1mm", "2mm", "1mm", "1mm") if cols < 4 else (".7mm", "1.5mm", ".8mm", ".7mm")
    tight = "\\everymath{\\medmuskip=2.4mu\\thickmuskip=3mu}" if wide else ""
    return (f"{{{tight}\\setlength{{\\tabcolsep}}{{{1.3 if wide else 2.5}pt}}\\renewcommand{{\\arraystretch}}{{1.12}}\\begin{{tabular}}{{@{{\\hspace{{{a[0]}}}}}l@{{\\hspace{{{a[1]}}}}}l@{{\\hspace{{{a[2]}}}}}l@{{\\hspace{{{a[3]}}}}}}}"
            + "\\\\\n".join(rows) + "\\end{tabular}}")


def order(n):
    return [(i, i + l - 1) for l in range(2, n + 1) for i in range(1, n - l + 2)]


def chain_steps(p, cols=3, cw=.74, ch=.44, font="\\footnotesize"):
    mc = al.matrix_chain(p)
    n, items, done = mc["n"], [], set()
    pairs = [(i, i + 1) for i in range(1, n)]
    done |= set(pairs)
    # length 2: no choice
    calc = "\\\\".join(f"$M[{i},{j}]={p[i - 1]}\\cdot{p[i]}\\cdot{p[j]}={mc['M'][i, j]}$" for i, j in pairs)
    G = fg.tri(mc, done, None, False, "M", cw, ch, path=pairs, font=font)
    items.append(("Length 2: no choice", f"{G}\\par\\vspace{{1mm}}{{{font}\\begin{{tabular}}{{@{{}}l@{{}}}}{calc}\\end{{tabular}}}}"))
    for ij in order(n)[n - 1:]:
        done.add(ij)
        i, j = ij
        G = fg.tri(mc, set(done), ij, True, "M", cw, ch, font=font)
        items.append((f"$M[{i},{j}]={mc['M'][ij]}$,{chr(92) + 'enspace' if cols < 4 else ''} $S[{i},{j}]={mc['S'][ij]}$", f"{G}\\par\\vspace{{1mm}}{{{font} {cand_lines(mc, ij, cols)}}}"))
    return steps(cols, items)


def split_tree(p, dx=1.35, dy=1.05):
    mc = al.matrix_chain(p)
    b, cnt = [W], [0]

    def walk(i, j, d):
        me = f"t{cnt[0]}"
        cnt[0] += 1
        if i == j:
            x = (i - 1) * dx
            b.append(f"\\node[draw=c-good,fill=c-goodbg,rounded corners=1mm,font=\\small\\bfseries,minimum size=6mm,inner sep=2pt]({me}) at ({x:.2f},{-d * dy:.2f}){{$A_{{{i}}}$}};\n")
            return me, x
        k = mc["S"][i, j]
        l, r = walk(i, k, d + 1), walk(k + 1, j, d + 1)
        x = (l[1] + r[1]) / 2
        b.append(f"\\node[draw=c-now,fill=c-nowbg,rounded corners=1mm,font=\\footnotesize,inner sep=2.6pt]({me}) at ({x:.2f},{-d * dy:.2f}){{$S[{i},{j}]=\\mathbf{{{k}}}$}};\n")
        b.append(f"\\draw[line width=1.1pt,c-mute]({me})--({l[0]});\\draw[line width=1.1pt,c-mute]({me})--({r[0]});\n")
        return me, x

    walk(1, mc["n"], 0)
    return pic("".join(b))


def used_cells(mc):
    out = []

    def walk(i, j):
        if i < j:
            out.append((i, j))
            walk(i, mc["S"][i, j])
            walk(mc["S"][i, j] + 1, j)
    walk(1, mc["n"])
    return out


def chain_calc(p, minlen=3):
    """All candidates of all cells, in two columns of small coloured tables."""
    mc = al.matrix_chain(p)
    items = [(f"$M[{i},{j}]={mc['M'][i, j]}$,\\enspace $S[{i},{j}]={mc['S'][i, j]}$", "{\\scriptsize " + cand_lines(mc, (i, j)) + "}") for i, j in order(mc["n"]) if j - i + 1 >= minlen]
    return items


for tag, p, cw in [("b1", da.MC_1, .74), ("b2", da.MC_2, .70), ("as", da.MC_A, .78), ("s1", da.MC_S1, .9), ("s2", da.MC_S2, .9), ("x", da.MC_X, .82), ("t", da.MC_T, .8)]:
    mc = al.matrix_chain(p)
    OUT[f"08_{tag}_M"] = fg.tri(mc, cw=max(cw, .9), ch=.52, path=[(1, mc["n"])])
    OUT[f"08_{tag}_S"] = fg.tri(mc, which="S", cw=.62, ch=.52, path=used_cells(mc))
    OUT[f"08_{tag}_tree"] = split_tree(p, dx=1.35 if mc["n"] <= 6 else 1.5)
    OUT[f"08_{tag}_paren"] = "$" + al.paren(mc["S"], 1, mc["n"], True)[1:-1] + "$"
    OUT[f"08_{tag}_best"] = f"$M[1,{mc['n']}]=\\mathbf{{{mc['best']:,}}}$".replace(",", "\\,").replace("[1\\,", "[1,")
    OUT[f"08_{tag}_posts"] = posts(p, dx=1.75 if mc["n"] <= 6 else 1.5)
OUT["08_b1_steps"] = chain_steps(da.MC_1, 3, .74, .44)
OUT["08_card"] = fg.tri(al.matrix_chain(da.MC_1), None, (1, 4), True, cw=.9, ch=.52)       # picture on the home page of the website
OUT["08_b2_steps"] = chain_steps(da.MC_2, 3, .68, .42)
OUT["08_as_steps"] = chain_steps(da.MC_A, 3, .68, .42)
OUT["08_t_steps"] = chain_steps(da.MC_T, 4, .63, .42, "\\scriptsize")
OUT["08_s1_steps"] = chain_steps(da.MC_S1, 3, .79, .42, "\\scriptsize")
OUT["08_s2_steps"] = chain_steps(da.MC_S2, 3, .79, .42, "\\scriptsize")
OUT["08_x_steps"] = chain_steps(da.MC_X, 3, .6, .38, "\\scriptsize")

# exam question: some cells are hidden behind letters
mx = al.matrix_chain(da.MC_X)
OUT["08_x_Mq"] = fg.tri(mx, cw=.8, ch=.5, hide={(4, 7): "A", (1, 8): "B"})
OUT["08_x_Sq"] = fg.tri(mx, which="S", cw=.55, ch=.5, hide={(4, 7): "C", (1, 8): "D"})
OUT["08_x_A"] = cand_lines(mx, (4, 7))
OUT["08_x_B"] = cand_lines(mx, (1, 8))


# ====================================================================== 09 LCS
AR = {"d": "\\nwarrow", "u": "\\uparrow", "l": "\\leftarrow"}


def lcs_table(X, Y, r, cw=.95, ch=.58, font="\\footnotesize"):
    """The finished table with all arrows.  Green = a letter of the LCS, yellow = the way back without a letter."""
    G = fg.Grid(cw, ch, font)
    path, picks = set(r["path"]), set(r["picks"])
    for j in range(len(Y) + 1):
        G.text(-1, j, "$\\varnothing$" if j == 0 else Y[j - 1], "c-good" if any(b == j for _, b in picks) else "c-head", True)
    for i in range(len(X) + 1):
        G.text(i, -1, "$\\varnothing$" if i == 0 else X[i - 1], "c-good" if any(a == i for a, _ in picks) else "c-head", True)
        for j in range(len(Y) + 1):
            v, fill, bold = "0", "c-soft", False
            if i and j:
                v, fill = f"$\\scriptstyle{AR[r['a'][i][j]]}$\\,{r['c'][i][j]}", None
                if (i, j) in path:
                    fill, bold = "c-goodbg" if (i, j) in picks else "k5", True
            G.cell(i, j, v, fill, None, bold)
    return G.tex()


def lcs_panel(X, Y, r, now, cw, ch, font):
    """The table at the moment when box `now` gets its number.  There are hundreds of these pictures, so they are
    drawn with few commands: long lines for the grid, and one line of text (made of \\hc boxes) for each row."""
    n, m, (i0, j0) = len(X), len(Y), now
    box = lambda i, j, i2=None, j2=None: f"({(j - .5) * cw:.3f},{-(i - .5) * ch:.3f}) rectangle ({((j if j2 is None else j2) + .5) * cw:.3f},{-((i if i2 is None else i2) + .5) * ch:.3f})"
    win = {"d": (i0 - 1, j0 - 1), "u": (i0 - 1, j0), "l": (i0, j0 - 1)}[r["a"][i0][j0]]       # the number comes from here
    look = {win} if r["a"][i0][j0] == "d" else {(i0 - 1, j0), (i0, j0 - 1)}
    b = [f"\\fill[c-soft] {box(0, 0, 0, m)} {box(1, 0, n, 0)};\n"]
    b += [f"\\fill[{'c-read' if q == win else 'c-readbg'}] {box(*q)};" for q in sorted(look)]
    b.append(f"\\fill[c-nowbg] {box(i0, j0)};\n\\draw[c-line,line width=.5pt]")
    b += [f"({-.5 * cw:.3f},{-(i - .5) * ch:.3f})--({(m + .5) * cw:.3f},{-(i - .5) * ch:.3f})" for i in range(n + 2)]
    b += [f"({(j - .5) * cw:.3f},{.5 * ch:.3f})--({(j - .5) * cw:.3f},{-(n + .5) * ch:.3f})" for j in range(m + 2)]
    b.append(f";\n\\draw[c-now,line width=1.6pt,rounded corners=.3mm] {box(i0, j0)};\n")
    lab = lambda t, on, wide="": f"\\hc{wide}{{\\bfseries\\color{{{'c-now' if on else 'c-head'}}}{t}}}"
    rows = [(-1, "\\hc[.95]{}" + lab("$\\varnothing$", False) + "".join(lab(y, j == j0) for j, y in enumerate(Y, 1)))]
    for i in range(n + 1):
        t = lab(X[i - 1] if i else "$\\varnothing$", i == i0, "[.95]")
        for j in range(m + 1):
            if i > i0 and j or i == i0 and j > j0:
                break                                                                         # still empty
            v = r["c"][i][j] if i and j else 0
            sty = "\\bfseries\\color{c-now!75!black}" if (i, j) == now else ("\\bfseries\\color{white}" if (i, j) == win else ("\\bfseries " if (i, j) in look else ""))
            t += f"\\hc{{{sty}{v}}}"
        rows.append((i, t))
    b += [f"\\pgftext[left,x={-1.45 * cw:.3f}cm,y={-i * ch:.3f}cm]{{{font}\\hcw={cw}cm\\vphantom{{0}}\\smash{{{t}}}}}\n" for i, t in rows]
    b.append(f"\\path (0,{1.45 * ch:.3f});\n")                                  # room for the letters
    return pic("".join(b))


def lcs_steps(X, Y, cols=5, cw=.42, ch=.38, font="\\footnotesize", heads=True, gap=" "):
    """One panel per box.  heads = a small heading before each row of the table."""
    r = al.lcs(X, Y)
    out, items = [], []
    for i in range(1, len(X) + 1):
        for j in range(1, len(Y) + 1):
            a, v = r["a"][i][j], r["c"][i][j]
            x, y = X[i - 1], Y[j - 1]
            if a == "d":
                cap = f"{x} = {y}:{gap}$\\nwarrow$ $+1$ $\\rightarrow$ \\now{{{v}}}"
            else:
                u, l = r["c"][i - 1][j], r["c"][i][j - 1]
                cap = f"{x} $\\neq$ {y}:{gap}" + (f"$\\uparrow${u}, $\\leftarrow${l} $\\rightarrow$ \\now{{{v}}}")
            items.append((f"$c[{i},{j}]$", lcs_panel(X, Y, r, (i, j), cw, ch, font) + f"\\capt{{{cap}}}"))
        if heads:
            out.append(f"\\steprow{{Row {i}: letter \\textbf{{{X[i - 1]}}} of $X$}}\n" + steps(cols, items))
            items = []
    return "".join(out) if heads else steps(cols, items)


def match_lines(X, Y, picks, dx=.62, dy=1.05):
    b = []
    sx = {i for i, _ in picks}
    sy = {j for _, j in picks}
    off = (len(Y) - len(X)) * dx / 2
    x0, y0 = max(off, 0), max(-off, 0)
    for lab, y in (("$X$", 0), ("$Y$", -dy)):
        b.append(f"\\node[font=\\bfseries\\small,text=c-head] at (-.35,{y:.2f}){{{lab}}};\n")
    for i, c in enumerate(X, 1):
        b.append(f"\\node[draw={'c-good' if i in sx else 'c-line'},fill={'c-goodbg' if i in sx else 'white'},font=\\bfseries\\footnotesize,minimum size=4.8mm,inner sep=0pt](x{i}) at ({x0 + i * dx:.2f},0){{{c}}};\n")
    for j, c in enumerate(Y, 1):
        b.append(f"\\node[draw={'c-good' if j in sy else 'c-line'},fill={'c-goodbg' if j in sy else 'white'},font=\\bfseries\\footnotesize,minimum size=4.8mm,inner sep=0pt](y{j}) at ({y0 + j * dx:.2f},{-dy}){{{c}}};\n")
    for i, j in picks:
        b.append(f"\\draw[c-good,line width=1.6pt](x{i}.south)--(y{j}.north);\n")
    return pic("".join(b))


OUT["09_steps"] = lcs_steps(*da.LCS_S, heads=False)
OUT["09_c_steps"] = lcs_steps(*da.LCS_C, 4, .297, .34, "\\scriptsize")
OUT["09_x2_steps"] = lcs_steps(*da.LCS_X2, 4, .42, .32)
OUT["09_x1_steps"] = lcs_steps(*da.LCS_X1, 4, .42, .37)
OUT["09_t_steps"] = lcs_steps(*da.LCS_T, 5, .271, .34, "\\scriptsize")
OUT["09_w_steps"] = lcs_steps(*da.LCS_W, 6, .296, .34, "\\scriptsize", gap="\\\\")
for tag, (X, Y), cw, ch in [("s", da.LCS_S, .82, .56), ("c", da.LCS_C, .95, .58), ("x1", da.LCS_X1, .95, .58), ("x2", da.LCS_X2, 1.0, .56), ("t", da.LCS_T, .95, .58), ("w", da.LCS_W, .95, .58)]:
    r = al.lcs(X, Y)
    OUT[f"09_{tag}_table"] = lcs_table(X, Y, r, cw, ch)
    OUT[f"09_{tag}_lines"] = match_lines(X, Y, r["picks"])
    OUT[f"09_{tag}_best"] = f"length \\textbf{{{r['best']}}},\\quad LCS = \\textbf{{{r['seq']}}}"

# what is a subsequence?
OUT["09_sub"] = pic(W + "".join(
    f"\\node[draw={'c-good' if k in keep else 'c-line'},fill={'c-goodbg' if k in keep else 'white'},font=\\bfseries\\footnotesize,text={'c-ink' if k in keep else 'c-gray'},minimum size=5mm,inner sep=0pt] at ({k * .62:.2f},{y}){{{c}}};\n"
    + ("" if k in keep else f"\\draw[c-bad,line width=1pt] ({k * .62 - .17:.2f},{y - .17})--({k * .62 + .17:.2f},{y + .17});\n")
    for y, keep in ((0, {1, 2, 5, 6}), (-.85, {0, 3, 4})) for k, c in enumerate("ABCBDAB")) +
    "\\node[w,anchor=west] at (4.3,0){$\\rightarrow$\\enspace \\textbf{B C A B} is a subsequence of ABCBDAB};\n"
    "\\node[w,anchor=west] at (4.3,-.85){$\\rightarrow$\\enspace \\textbf{A B D} is a subsequence too};\n")


def lcs_rule(kind):
    """The three cases as a 2x2 corner of the table."""
    G = fg.Grid(1.0, .68, "\\small")
    val = {"d": ("4", "4", "4", "5"), "u": ("3", "4", "3", "4"), "t": ("3", "4", "4", "4"), "l": ("3", "3", "4", "4")}[kind]
    let = {"d": ("B", "B"), "u": ("B", "D"), "l": ("B", "D"), "t": ("B", "D")}[kind]
    G.text(1, -.95, let[0], "c-now", True)
    G.text(-1, 1, let[1], "c-now", True)
    rd = {"d": {(0, 0)}, "u": {(0, 1), (1, 0)}, "l": {(0, 1), (1, 0)}, "t": {(0, 1), (1, 0)}}[kind]
    for k, (i, j) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        G.cell(i, j, val[k], "c-nowbg" if (i, j) == (1, 1) else ("c-readbg" if (i, j) in rd else None), None, (i, j) in rd or (i, j) == (1, 1))
    a, b = {"d": ("(.27,-.2)", "(.72,-.5)"), "u": ("(1,-.2)", "(1,-.47)"), "t": ("(1,-.2)", "(1,-.47)"), "l": ("(.24,-.68)", "(.72,-.68)")}[kind]
    G.raw(f"\\draw[-{{Stealth[length=1.8mm]}},c-now,line width=1.5pt] {a}--{b};\n")
    return G.tex()


for k in "dult":
    OUT[f"09_rule_{k}"] = lcs_rule(k)


# ====================================================================== 10 knapsack 0/1
def items_pic(sizes, values, C, taken=None, W_=11.0, label="bag", h=.62):
    """Items as blocks: width = size.  Below: the bag with the chosen items."""
    tot = sum(sizes)
    u = min(W_ / (tot + .25 * len(sizes) * tot / 14), 11.5 / C)
    b, x = [W], 0.0
    taken = taken if taken is not None else []
    for i, (s, v) in enumerate(zip(sizes, values), 1):
        on = i in taken
        b.append(f"\\draw[draw={'c-good' if on else 'c-mute'},fill={'c-goodbg' if on else 'c-soft'},line width={1.2 if on else .7}pt] ({x:.2f},0) rectangle ({x + s * u:.2f},{h});\n")
        b.append(f"\\node[font=\\bfseries\\footnotesize] at ({x + s * u / 2:.2f},{h / 2:.2f}){{{v}}};\n")
        b.append(f"\\node[font=\\scriptsize,text=c-mute,anchor=south] at ({x + s * u / 2:.2f},{h:.2f}){{item {i}}};\n")
        b.append(f"\\node[font=\\scriptsize,text=c-read,anchor=north] at ({x + s * u / 2:.2f},0){{size {s}}};\n")
        x += s * u + .22
    return pic("".join(b))


def bag_pic(sizes, values, C, taken, width=9.0, h=.72):
    u = width / C
    b, x = [W], 0.0
    b.append(f"\\draw[draw=c-ink,line width=1.2pt,fill=white] (0,0) rectangle ({width:.2f},{h});\n")
    for i in taken:
        s, v = sizes[i - 1], values[i - 1]
        b.append(f"\\draw[draw=c-good,fill=c-goodbg,line width=1.1pt] ({x:.2f},0) rectangle ({x + s * u:.2f},{h});\n")
        small = "\\scriptsize " if s * u < 1.15 else ""            # narrow items: smaller name, so it stays off the borders
        b.append(f"\\node[w,font=\\footnotesize] at ({x + s * u / 2:.2f},{h / 2:.2f}){{{small}item {i}\\\\[-1pt]\\footnotesize\\textbf{{{v}}}}};\n")
        b.append(f"\\node[font=\\scriptsize,text=c-read,anchor=north] at ({x + s * u / 2:.2f},0){{size {s}}};\n")
        x += s * u
    if x < width - .01:
        left = C - sum(sizes[i - 1] for i in taken)
        b.append(f"\\node[font=\\scriptsize\\itshape,text=c-mute] at ({(x + width) / 2:.2f},{h / 2:.2f}){{{'empty ' if (width - x) > 1 else ''}{left}}};\n")
    b.append(f"\\node[w,anchor=east] at (-.12,{h / 2:.2f}){{\\textbf{{bag}}, room {C}}};\n")
    return pic("".join(b))


def ks_grid(sizes, values, C, upto=None, now=None, path=False, cw=.66, ch=.42, hide=None, calc=False, font="\\footnotesize", labels=True, plain=False):
    r = al.knapsack(sizes, values, C)
    n = len(sizes)
    G = fg.Grid(cw, ch, font)
    last = n if upto is None else upto
    row_ = {c: k for k, c in enumerate(r["caps"])}
    pc = {}
    if path:
        for c, j in r["path"]:
            pc[c, j] = "k5"
        for (c, j), (c2, j2) in zip(r["path"], r["path"][1:]):
            if c2 != c or r["KS"][c, j] != r["KS"][c, j2]:
                pc[c, j] = "c-goodbg"
    G.text(-1, -1.05, "$c\\backslash j$", "c-mute", font="\\scriptsize")
    for j in range(last + 1):
        G.text(-1, j, str(j), "c-now" if j == now else "c-head", True)
        if labels and j:
            G.text(-1.95, j, f"{sizes[j - 1]}", "c-read", font="\\scriptsize")
            G.text(-2.75, j, f"{values[j - 1]}", "c-good", font="\\scriptsize\\bfseries")
    if labels:
        G.raw(f"\\node[anchor=east,font=\\scriptsize,text=c-read,inner sep=1pt] at {G.xy(-1.95, -.2)}{{size}};\\node[anchor=east,font=\\scriptsize\\bfseries,text=c-good,inner sep=1pt] at {G.xy(-2.75, -.2)}{{value}};\n")
    for c in r["caps"]:
        i = row_[c]
        G.text(i, -1.05, str(c), "c-mute", True)
        for j in range(last + 1):
            v, fill, bold, col = str(r["KS"][c, j]), None, False, None
            if j == 0:
                fill = "c-soft"
            elif not plain and r["why"][c, j][0] == "take" and not now and not path:
                fill = "c-goodbg"
            if now is not None and j == now - 1:
                fill = "c-readbg"
            if j == now:
                fill, bold = ("c-goodbg", True) if r["why"][c, j][0] == "take" else ("c-nowbg", False)
            if (c, j) in pc:
                fill, bold = pc[c, j], True
            if hide and (c, j) in hide:
                v, bold, col = hide[c, j], True, "c-bad"
            G.cell(i, j, v, fill, col, bold)
    if now:
        s, v = sizes[now - 1], values[now - 1]
        G.frame(0, now, "c-now", 1.4, h=len(r["caps"]))
        took = [c for c in r["caps"] if r["why"][c, now][0] == "take"]
        if took:                                      # one example arrow: the jump of s_j upwards
            c = took[-1]
            G.frame(row_[c - s], now - 1, "c-good", 1.2)
            G.raw(f"\\draw[-{{Stealth[length=1.9mm,width=1.7mm]}},c-good,line width=1.3pt] {G.xy(row_[c - s], now - 1, .32, .32 if s else 0)}--{G.xy(row_[c], now, -.42, -.2)};\n")
        if calc:
            xl, xt = (now + 1.5), (now + (3.9 if max(values) > 99 else 3.3))
            G.text(-1, xl, "leave", "c-mute", font="\\scriptsize\\bfseries")
            G.text(-1, xt, f"take: $+{v}$", "c-mute", font="\\scriptsize\\bfseries")
            for c in r["caps"]:
                kind, skip, take = r["why"][c, now]
                win = kind == "take"
                G.text(row_[c], xl, str(skip), None if not win else "c-gray", not win, font="\\scriptsize" if win else font)
                if take is None:
                    G.text(row_[c], xt, "\\textit{too big}", "c-gray", font="\\scriptsize")
                else:
                    G.text(row_[c], xt, f"{r['KS'][c - s, now - 1]}+{v}={take}", "c-good" if win else "c-gray", win, font="\\scriptsize" if not win else font)
    if path:
        for (c, j), (c2, j2) in zip(r["path"], r["path"][1:]):
            i, i2 = row_[c], row_[c2]
            if c == c2 and r["KS"][c, j] == r["KS"][c, j2]:
                G.raw(f"\\draw[-{{Stealth[length=1.5mm]}},c-mute,line width=1pt] {G.xy(i, j, -.33)}--{G.xy(i, j2, .33)};\n")
            else:
                G.raw(f"\\draw[-{{Stealth[length=1.9mm]}},c-good,line width=1.5pt] {G.xy(i, j, -.3, -.3)}--{G.xy(i2, j2, .3, .3)};\n")
    return G.tex()


def ks_steps(sizes, values, C, cols=2, cw=.62, ch=.41):
    items, font = [], "\\scriptsize" if al.knapsack(sizes, values, C)["best"] > 99 else "\\footnotesize"      # three digits need air
    for j in range(1, len(sizes) + 1):
        items.append((f"Item {j}: size {sizes[j - 1]}, value {values[j - 1]}", ks_grid(sizes, values, C, j, j, cw=cw, ch=ch, calc=True, labels=False, font=font)))
    return steps(cols, items)


for tag, (s, v, C), cw, ch in [("a", da.KS_A, .95, .5), ("b", da.KS_B, .95, .52), ("c", da.KS_C, .95, .5), ("s1", da.KS_S1, .95, .5), ("s2", da.KS_S2, .95, .5),
                               ("x", da.KS_X, .85, .48), ("x2", da.KS_X2, .85, .48), ("t", da.KS_T, .9, .48)]:
    r = al.knapsack(s, v, C)
    OUT[f"10_{tag}_items"] = items_pic(s, v, C)
    OUT[f"10_{tag}_table"] = ks_grid(s, v, C, cw=cw, ch=ch, path=True)
    OUT[f"10_{tag}_steps"] = ks_steps(s, v, C, cw=.56 if tag == "x2" else .62)
    OUT[f"10_{tag}_bag"] = bag_pic(s, v, C, r["items"])
    OUT[f"10_{tag}_best"] = f"value \\textbf{{{r['best']}}} with items {', '.join(map(str, r['items']))}"
    OUT[f"10_{tag}_check"] = f"values ${'+'.join(str(v[i - 1]) for i in r['items'])}={sum(v[i - 1] for i in r['items'])}$;\\quad sizes ${'+'.join(str(s[i - 1]) for i in r['items'])}={sum(s[i - 1] for i in r['items'])}\\le{C}$"
    OUT[f"10_{tag}_step"] = str(r["step"])
OUT["10_x_q"] = ks_grid(*da.KS_X, cw=.85, ch=.48, plain=True, hide={(35, 4): "a", (35, 5): "b", (35, 6): "c", (40, 4): "d", (40, 5): "e", (40, 6): "f"})


# ====================================================================== 11 rod cutting
def rod_steps(P, L, cols=3, u=.5):
    r, items = al.rod(P, L), []
    for j in range(1, L + 1):
        b, first = [W], True
        for k, o in enumerate(r["opts"][j]):
            y, win = -k * .52, o["total"] == r["RC"][j] and first
            if win:
                first = False
            i = o["i"]
            b.append(f"\\node[font=\\scriptsize,text=c-mute,anchor=east] at (-.05,{y:.2f}){{$i={i}$}};\n")
            b.append(f"\\draw[draw=c-now,fill=c-nowbg,line width=.8pt] (0,{y - .17:.2f}) rectangle ({i * u - .03:.2f},{y + .17:.2f});\\node[font=\\scriptsize\\bfseries] at ({i * u / 2:.2f},{y:.2f}){{{o['price']}}};\n")
            if j > i:
                b.append(f"\\draw[draw=c-read,fill=c-readbg,line width=.6pt] ({i * u + .03:.2f},{y - .17:.2f}) rectangle ({j * u:.2f},{y + .17:.2f});\\node[font=\\scriptsize\\bfseries] at ({(i + j) * u / 2:.2f},{y:.2f}){{{o['rest']}}};\n")
            t = f"${o['price']}+{o['rest']}=\\mathbf{{{o['total']}}}$" if win else f"${o['price']}+{o['rest']}={o['total']}$"
            b.append(f"\\node[anchor=west,font=\\footnotesize,text={'c-good' if win else 'c-mute'}] at ({j * u + .08:.2f},{y:.2f}){{{t}{' $\\checkmark$' if win else ''}}};\n")
        items.append((f"Length $j={j}$", pic("".join(b)) + f"\\capt{{$RC({j})={r['RC'][j]}$,\\enspace $S({j})={r['S'][j]}$}}"))
    return steps(cols, items)


def rod_table(P, L, cw=1.05, ch=.5, focus=()):
    """Column j holds all options for a rod of length j; the biggest wins.  focus = columns with a red frame."""
    r, G = al.rod(P, L), fg.Grid(cw, ch)
    G.raw(f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-head] at {G.xy(0, .4)}{{rod length $j$}};\n")
    for j in range(1, L + 1):
        G.text(0, j, str(j), "c-head", True)
    for i in range(1, L + 1):
        G.raw(f"\\node[anchor=east,font=\\footnotesize,text=c-mute] at {G.xy(i, .4)}{{first piece {i}, price {P[i - 1]}}};\n")
        for j in range(i, L + 1):
            o = r["opts"][j][i - 1]
            win = i == r["S"][j]
            G.cell(i, j, f"{o['price']}+{o['rest']}={o['total']}" if cw > 1.2 else str(o["total"]), "c-goodbg" if win else None, None if win else "c-mute", win)
    for k, (lab, vals) in enumerate((("$RC(j)$ = biggest", r["RC"]), ("$S(j)$ = its first piece", r["S"]))):
        y = L + 1.35 + k
        G.raw(f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-head] at {G.xy(y, .4)}{{{lab}}};\n")
        for j in range(1, L + 1):
            G.cell(y, j, str(vals[j]), "c-nowbg" if k == 0 else "c-soft", None, True)
    for j in focus:
        G.frame(.93, j, "c-bad", 1.5, h=L + 2.47)
    return G.tex()


def rod_vectors(P, L, hide_r=None, hide_s=None, path=False, cw=.95):
    r, G = al.rod(P, L), fg.Grid(cw, .52)
    hide_r, hide_s = hide_r or {}, hide_s or {}
    for y, lab in enumerate(("length $j$", "$RC(j)$", "$S(j)$")):
        G.raw(f"\\node[anchor=east,font=\\footnotesize{'\\bfseries' if y else ''},text={'c-head' if y else 'c-mute'}] at {G.xy(y, -.65)}{{{lab}}};\n")
    stops, j = [], L
    while path and j > 0:
        stops.append(j)
        j -= r["S"][j]
    for j in range(L + 1):
        G.text(0, j, str(j), "c-mute")
        G.cell(1, j, hide_r.get(j, str(r["RC"][j])), None, "c-bad" if j in hide_r else None, j in hide_r or j == L)
        G.cell(2, j, hide_s.get(j, "--" if j == 0 else str(r["S"][j])), "c-goodbg" if j in stops else None, "c-bad" if j in hide_s else None, j in hide_s or j in stops)
    for a in stops:
        t = a - r["S"][a]
        G.raw(f"\\draw[-{{Stealth[length=1.9mm]}},c-good,line width=1.4pt] {G.xy(2.55, a, -.08)} to[bend left=35] node[below,font=\\scriptsize\\bfseries,inner sep=1.5pt]{{cut {r['S'][a]}}} {G.xy(2.55, t, .08)};\n")
    return G.tex()


def rod_cut(P, L, u=1.1, pieces=None):
    r = al.rod(P, L)
    b, x = [W], 0.0
    for k in pieces or r["pieces"]:
        b.append(f"\\draw[draw=c-good,fill=c-goodbg,line width=1.1pt] ({x + .04:.2f},-.3) rectangle ({x + k * u - .04:.2f},.3);\\node[w] at ({x + k * u / 2:.2f},0){{\\textbf{{{P[k - 1]}}}}};\\node[font=\\scriptsize,text=c-read,anchor=north] at ({x + k * u / 2:.2f},-.32){{length {k}}};\n")
        x += k * u
    return pic("".join(b))


def ruler(P, u=.62):
    """The price list as pieces of growing length."""
    b = [W]
    for i, p in enumerate(P, 1):
        y = -(i - 1) * .46
        b.append(f"\\draw[draw=c-now,fill=c-nowbg,line width=.8pt] (0,{y - .15:.2f}) rectangle ({i * u:.2f},{y + .15:.2f});\n")
        for q in range(1, i):
            b.append(f"\\draw[c-now!55,line width=.4pt] ({q * u:.2f},{y - .15:.2f})--({q * u:.2f},{y + .15:.2f});\n")
        b.append(f"\\node[anchor=east,font=\\footnotesize,text=c-mute] at (-.08,{y:.2f}){{length {i}}};\\node[anchor=west,font=\\footnotesize\\bfseries] at ({i * u + .08:.2f},{y:.2f}){{{p}}};\n")
    return pic("".join(b))


for tag, P, L in [("a", da.ROD_1, 5), ("b", da.ROD_2, 10), ("x", da.ROD_X, 6), ("t", da.ROD_T, 6)]:
    r = al.rod(P, L)
    OUT[f"11_{tag}_steps"] = rod_steps(P, L, *{"a": (3, .47), "b": (2, .5), "x": (3, .43), "t": (3, .37)}[tag])
    OUT[f"11_{tag}_table"] = rod_table(P, L, 1.72 if L <= 6 else 1.02, focus=(4, 6) if tag == "x" else ())
    OUT[f"11_{tag}_vec"] = rod_vectors(P, L, path=True, cw=1.0 if L <= 6 else .95)
    OUT[f"11_{tag}_cut"] = rod_cut(P, L, 1.1 if L <= 6 else 1.0)
    OUT[f"11_{tag}_price"] = ruler(P, .62 if L <= 6 else .5)
    OUT[f"11_{tag}_best"] = f"$RC({L})=\\mathbf{{{r['best']}}}$ with pieces {', '.join(map(str, r['pieces']))}:\\enspace ${'+'.join(str(P[k - 1]) for k in r['pieces'])}$"
OUT["11_x_q"] = rod_vectors(da.ROD_X, 6, {4: "a", 6: "b"}, {4: "c", 6: "d"})


def rod_idea():
    P, b = da.ROD_1, [W]
    for r_, ps in enumerate(([5], [4, 1], [3, 2], [3, 1, 1], [1, 1, 1, 1, 1])):
        y, x, u = -r_ * .56, 0.0, .72
        tot = sum(P[k - 1] for k in ps)
        good = ps == [3, 1, 1]
        for k in ps:
            b.append(f"\\draw[draw={'c-good' if good else 'c-mute'},fill={'c-goodbg' if good else 'c-soft'},line width={1.2 if good else .7}pt] ({x + .03:.2f},{y - .19:.2f}) rectangle ({x + k * u - .03:.2f},{y + .19:.2f});\\node[font=\\footnotesize\\bfseries] at ({x + k * u / 2:.2f},{y:.2f}){{{P[k - 1]}}};\n")
            x += k * u
        t = "+".join(str(P[k - 1]) for k in ps) + (f"={tot}" if len(ps) > 1 else "")
        b.append(f"\\node[anchor=west,font=\\footnotesize,text={'c-good' if good else 'c-ink'}] at ({5 * u + .1:.2f},{y:.2f}){{${t}$ {'\\textbf{best}' if good else ''}}};\n")
    return pic("".join(b))


OUT["11_idea"] = rod_idea()
OUT["11_first"] = pic(W +
    "\\draw[draw=c-now,fill=c-nowbg,line width=1pt] (0,-.28) rectangle (3.2,.28);\\node[w] at (1.6,0){first piece, length $i$};"
    "\\draw[draw=c-read,fill=c-readbg,line width=1pt] (3.3,-.28) rectangle (8.0,.28);\\node[w] at (5.65,0){rest, length $j-i$};\n"
    "\\node[w,text=c-now,anchor=north] at (1.6,-.32){$P_i$};\\node[w,text=c-read,anchor=north] at (5.65,-.32){$RC(j-i)$};\n"
    "\\draw[decorate,decoration={brace,amplitude=1.6mm},c-mute] (0,.36)--(8.0,.36) node[midway,above=1.6mm,w]{rod of length $j$};\n")


# ---------------------------------------------------------------------- when does DP work? (notebook, 7 December)
def dp_lines(w=1.0, h=.5, gap=.86):
    """The five DP problems: what stands in the line, what is solved, what comes now."""
    rows = [("Coin row", [["C_1", "C_2", "\\cdots", "C_{k-1}", "C_k", "\\cdots", "C_n"]], "the first $k$ coins"),
            ("Matrix chain", [["A_1", "A_2", "\\cdots", "A_{k-1}", "A_k", "\\cdots", "A_n"]], "a short chain, then a longer one"),
            ("LCS", [["x_1", "x_2", "\\cdots", "x_{i-1}", "x_i", "\\cdots", "x_m"], ["y_1", "y_2", "\\cdots", "y_{j-1}", "y_j", "\\cdots", "y_n"]], "the first letters of both words"),
            ("0/1 knapsack", [["0", "1", "\\cdots", "c-1", "c", "\\cdots", "C"]], "a bag with less room, fewer items"),
            ("Rod cutting", [["1", "2", "\\cdots", "j-1", "j", "\\cdots", "L"]], "a shorter rod")]
    b, y = [], 0.0
    x0 = 7 * w + .35
    b.append(f"\\node[anchor=west,font=\\footnotesize\\bfseries,text=c-head] at ({x0:.2f},.62){{the small problem}};\n")
    for title, lines, small in rows:
        mid = y - (len(lines) - 1) * h / 2
        b.append(f"\\node[anchor=east,font=\\footnotesize\\bfseries] at (-.2,{mid:.2f}){{{title}}};\n")
        for line in lines:
            for i, t in enumerate(line):
                f, d, lw = ("c-readbg", "c-read", .6) if i < 4 else (("c-nowbg", "c-now", 1.2) if i == 4 else ("white", "c-line", .5))
                b.append(f"\\node[draw={d},fill={f},line width={lw}pt,minimum width={w - .06:.2f}cm,minimum height={h - .06:.2f}cm,inner sep=0pt,font=\\footnotesize] at ({(i + .5) * w:.2f},{y:.2f}){{${t}$}};\n")
            y -= h
        b.append(f"\\node[anchor=west,font=\\footnotesize] at ({x0:.2f},{mid:.2f}){{{small}}};\n")
        y -= gap - h
    b.append(f"\\draw[decorate,decoration={{brace,amplitude=1.4mm}},c-read] (.05,.33)--({4 * w - .05:.2f},.33) node[midway,above=1.3mm,font=\\footnotesize,text=c-read]{{solved before}};\n")
    b.append(f"\\node[font=\\footnotesize\\bfseries,text=c-now] at ({4.5 * w:.2f},.62){{now}};\n")
    return pic("".join(b))


def tsp_three():
    d = da.TSP_4
    P = {1: (0, 0), 2: (1.3, 1.35), 3: (2.9, .2)}
    node = lambda v, s: f"\\node[{s}](n{v}) at {P[v]}{{{v}}};"
    way = lambda a, b, s, o="": f"\\draw[{s}] (n{a}) to[bend left=14] node[gw{o}]{{{d[min(a, b), max(a, b)]}}} (n{b});"
    room = "\\path (-.35,-.35) rectangle (3.25,1.7);"
    items = [("1 city", pic(room + node(1, "gT")) + "\\capt{No way at all: length 0.}"),
             ("2 cities", pic(room + node(1, "gT") + node(2, "gT") + way(1, 2, "gdtree") + way(2, 1, "gdtree"))
              + f"\\capt{{$d_{{12}}+d_{{21}}=2+2=4$}}"),
             ("3 cities", pic(room + node(1, "gT") + node(2, "gT") + node(3, "gN") + way(1, 2, "gdtree") + way(2, 1, "gbad,-{Stealth[length=2mm]}", ",text=c-bad") + way(2, 3, "gdnow") + way(3, 1, "gdnow"))
              + f"\\capt{{$d_{{12}}+d_{{23}}+d_{{31}}=2+6+9=17$\\\\\\bad{{The way back 2--1 is gone:}} the old 4 does not help.}}")]
    assert (d[1, 2], d[2, 3], d[1, 3]) == (2, 6, 9)
    return steps(3, items)


OUT["11_lines"], OUT["11_tsp"] = dp_lines(), tsp_three()
