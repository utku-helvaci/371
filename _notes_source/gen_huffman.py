"""Step pictures for topic 16 (Huffman codes)."""
import algos as al
import data as da
from figs import pic, steps

OUT = {}
W = "\\tikzset{w/.style={font=\\footnotesize,align=center,inner sep=1pt}}\n"
STY = {"plain": "draw=c-mute,fill=c-soft,line width=.6pt", "now": "draw=c-now,fill=c-nowbg,line width=1.2pt",
       "good": "draw=c-good,fill=c-goodbg,line width=1pt", "bad": "draw=c-bad,fill=c-badbg,line width=1pt", "white": "draw=c-ink,fill=white,line width=.7pt"}


def counted(text):
    return [(a, text.count(a)) for a in dict.fromkeys(text)]


# ---------------------------------------------------------------------- trees
def place(t, x=0.0, d=0):
    """(tree, x, depth) of every node, leaves one unit apart; returns the list and the width in leaves."""
    if t["kids"] is None:
        return [(t, x, d)], 1
    left, a = place(t["kids"][0], x, d + 1)
    right, b = place(t["kids"][1], x + a, d + 1)
    return [(t, (left[0][1] + right[0][1]) / 2, d)] + left + right, a + b


def tree(t, tag, x0=0.0, dx=.86, dy=.92, root="white", leaf="plain", bits=False, hot=False, path=None, ring=None, numbers=True):
    """One tree.  hot: the two edges under the root are new.  path = bits of a way that is drawn orange.  ring = path of the node we stand at."""
    nodes, _ = place(t)
    b, where = [], {}

    def walk(u, p):
        where[id(u)] = p
        if u["kids"]:
            walk(u["kids"][0], p + "0")
            walk(u["kids"][1], p + "1")

    walk(t, "")
    names = {}
    for i, (u, x, d) in enumerate(nodes):
        n = names[id(u)] = f"{tag}{i}"
        at = f"({x0 + x * dx:.3f},{-d * dy:.3f})"
        p = where[id(u)]
        on = path is not None and path.startswith(p)
        if u["kids"] is None:
            st = STY["good"] if on and p == path else STY[leaf]
            txt = f"\\textbf{{{u['name']}}}" + (f"\\\\[-.7mm]{{\\scriptsize {u['w']}}}" if numbers else "")
            b.append(f"\\node[{st},rounded corners=.7mm,minimum width=6.2mm,minimum height={'7.4' if numbers else '5.2'}mm,inner sep=0pt,align=center,font=\\footnotesize]({n}) at {at}{{{txt}}};\n")
        else:
            st = STY[root] if d == 0 else STY["white"]
            st = STY["now"] if on and path else st
            b.append(f"\\node[{st},circle,minimum size={'6.4' if numbers else '4'}mm,inner sep=0pt,font=\\bfseries\\scriptsize]({n}) at {at}{{{u['w'] if numbers else ''}}};\n")
        if ring is not None and p == ring:
            b.append(f"\\node[draw=c-now,line width=1.4pt,circle,minimum size={9.6 if u['kids'] is None else (8.6 if numbers else 6.2)}mm,inner sep=0pt] at ({n}){{}};\n")
    for u, x, d in nodes:
        for k, kid in enumerate(u["kids"] or ()):
            q = where[id(kid)]
            st = "gnow" if (hot and d == 0) or (path is not None and path.startswith(q)) else ("gtree" if leaf == "good" else "ge")
            col = "c-now" if path is not None and path.startswith(q) else "c-ink"
            lab = f"node[pos=.5,anchor=south {'west' if k else 'east'},inner sep=.7pt,font=\\bfseries\\footnotesize,text={col}]{{{k}}}" if bits else ""
            b.append(f"\\draw[{st}] ({names[id(u)]}) -- {lab} ({names[id(kid)]});\n")
    return "".join(b)


def chip(x, y, text, w, style, font="\\footnotesize"):
    return f"\\node[{STY[style]},rounded corners=.5mm,minimum width={w * 10 - .5:.1f}mm,minimum height=4.6mm,inner sep=0pt,font={font}] at ({x + w / 2:.3f},{y:.3f}){{{text}}};\n"


def list_row(trees, two=2, label="List"):
    """The sorted list: letters and number of every tree, the two smallest in orange."""
    b, x = [f"\\node[anchor=east,font=\\footnotesize\\bfseries,text=c-mute] at (-.1,0){{{label}}};\n"], 0.0
    for i, t in enumerate(trees):
        w = .52 + .17 * len(t["name"]) + .13 * (len(str(t["w"])) - 1)
        b.append(chip(x, 0, f"{t['name']}\\,\\textbf{{{t['w']}}}", w, "now" if i < two else "plain"))
        x += w + .05
    return pic("".join(b), "baseline=-0.6mm")


def huffman_steps(freq, cols=2, dx=1.1, dy=.95):
    r = al.huffman(freq)
    items = []
    for i, st in enumerate(r["steps"]):
        b, x = [], 0.0
        for j, t in enumerate(st["after"]):
            new = t is st["z"]
            b.append(tree(t, f"t{j}n", x, dx, dy, root="now" if new else "white", hot=new))
            x += (place(t)[1] + .12) * dx
        n = len(st["after"])
        a, c, z = st["x"], st["y"], st["z"]
        body = list_row(st["before"]) + "\\par\\vspace{2mm}" + pic("".join(b))
        body += f"\\capt{{{'One tree is left: finished.' if n == 1 else f'{n} trees are left.'}}}"
        items.append((f"Step {i + 1}: ${a['w']}+{c['w']}={z['w']}$", body))
    return steps(cols, items)


def code_table(freq):
    r = al.huffman(freq)
    letters = [a for a, _ in freq]
    n = len(letters)
    small = max(len(c) for c in r["code"].values())
    line = lambda head, cells, last: f"{head} & " + " & ".join(cells) + f" & {last}\\\\\n"
    return ("{\\small\\renewcommand{\\arraystretch}{1.25}\\begin{tabular}{@{}l" + "c" * n + "l@{}}\\toprule\n"
            + line("letter", [f"\\textbf{{{a}}}" for a in letters], "")
            + line("how often", [str(c) for _, c in freq], f"together {r['n']}") + "\\midrule\n"
            + line("\\good{code}", [f"\\good{{{r['code'][a]}}}" for a in letters], "")
            + line("bits for one letter", [str(len(r["code"][a])) for a in letters], "")
            + line("how often $\\times$ bits", [f"{c * len(r['code'][a])}" for a, c in freq], f"together \\textbf{{{r['bits']}}}")
            + "\\bottomrule\\end{tabular}}")


for tag, freq, cols in [("1", da.HUF_1, 2), ("2", da.HUF_2, 2), ("3", da.HUF_3, 2), ("4", counted(da.HUF_4), 2)]:
    r = al.huffman(freq)
    OUT[f"16_{tag}_steps"] = huffman_steps(freq, cols)
    OUT[f"16_{tag}_tree"] = pic(tree(r["root"], "r", dx=1.15, dy=.98, root="good", leaf="good", bits=True))
    OUT[f"16_{tag}_table"] = code_table(freq)
    OUT[f"16_{tag}_codes"] = ",\\enspace ".join(f"{a} = {r['code'][a]}" for a, _ in freq)
    OUT[f"16_{tag}_sum"] = f"the new numbers together: ${'+'.join(str(q['z']['w']) for q in r['steps'])}={r['bits']}$"
OUT["16_card"] = pic(tree(al.huffman(da.HUF_1)["root"], "r", dx=1.1, dy=.85, root="good", leaf="good", bits=True))


# ---------------------------------------------------------------------- the idea: the same word with two codes
def coded_word(text, code, u=.46):
    """Every letter is as wide as its code."""
    b, x = [], 0.0
    for q in text:
        w = len(code[q]) * u
        b.append(f"\\node[{STY['good']},rounded corners=.6mm,minimum width={w * 10 - .7:.1f}mm,minimum height=5.6mm,inner sep=0pt,font=\\bfseries\\footnotesize] at ({x + w / 2:.3f},0){{{q}}};\n")
        for i, c in enumerate(code[q]):
            b.append(f"\\node[font=\\footnotesize,text=c-read,inner sep=0pt] at ({x + (i + .5) * u:.3f},-.48){{{c}}};\n")
        x += w
    b.append(f"\\draw[|<->|,c-mute,line width=.6pt] (0,-.85)--({x:.3f},-.85) node[midway,fill=white,inner sep=1.5pt,font=\\footnotesize\\bfseries,text=c-ink]{{{sum(len(code[q]) for q in text)} bits}};\n")
    return "".join(b), x


W0 = al.huffman(counted(da.HUF_0))
FIXED0 = dict(A="00", B="01", N="10")
OUT["16_idea_fixed"] = pic("\\path (0,.3) rectangle (5.6,-1.05);" + coded_word(da.HUF_0, FIXED0)[0])
OUT["16_idea_huff"] = pic("\\path (0,.3) rectangle (5.6,-1.05);" + coded_word(da.HUF_0, W0["code"])[0])

# words of the topic on the tree of BANANA
OUT["16_words"] = pic(W + tree(W0["root"], "r", dx=1.5, dy=1.15, root="good", leaf="good", bits=True, numbers=False) +
    "\\draw[-{Stealth[length=1.5mm]},c-name] (-1.9,.55) node[w,left,text=c-name]{\\textbf{root}: start here} to[bend left=12] (.85,.1);\n"
    "\\draw[-{Stealth[length=1.5mm]},c-name] (-1.9,-.45) node[w,left,text=c-name]{\\textbf{left} = 0} to (.2,-.55);\n"
    "\\draw[-{Stealth[length=1.5mm]},c-name] (4.0,-.45) node[w,right,text=c-name]{\\textbf{right} = 1} to (2.05,-.55);\n"
    "\\draw[-{Stealth[length=1.5mm]},c-name] (4.0,-1.55) node[w,right,text=c-name,align=left]{\\textbf{leaf}: a letter} to[bend left=8] (3.45,-2.05);\n"
    "\\node[w,anchor=west,align=left] at (-4.75,-2.0){\\textbf{Code} of a letter = the bits on\\\\the way down. N: right, right = \\good{11}};\n")


# ---------------------------------------------------------------------- prefix codes
def trie(code, dx=1.05, dy=.86, bad=()):
    """The tree of any code, also of a bad one (a letter may stand on the way to another one)."""
    all_nodes = sorted({c[:i] for c in code.values() for i in range(len(c) + 1)}, key=lambda p: (len(p), p))
    who = {c: a for a, c in code.items()}
    # x: in-order position
    pos, nxt = {}, [0.0]

    def walk(p):
        kids = [q for q in (p + "0", p + "1") if q in all_nodes]
        if not kids:
            pos[p] = nxt[0]
            nxt[0] += 1
        else:
            for q in kids:
                walk(q)
            pos[p] = (pos[kids[0]] + pos[kids[-1]]) / 2 if len(kids) == 2 else pos[kids[0]] + (.5 if kids[0][-1] == "0" else -.5)

    walk("")
    b = []
    for p in all_nodes:
        at = f"({pos[p] * dx:.2f},{-len(p) * dy:.2f})"
        if p in who:
            st = "bad" if who[p] in bad else "good"
            b.append(f"\\node[{STY[st]},rounded corners=.7mm,minimum size=5.4mm,inner sep=0pt,font=\\bfseries\\footnotesize](n{p}e) at {at}{{{who[p]}}};\n")
        else:
            b.append(f"\\node[{STY['white']},circle,minimum size=3.6mm,inner sep=0pt](n{p}e) at {at}{{}};\n")
    for p in all_nodes[1:]:
        b.append(f"\\draw[{'gbad,solid' if p[:-1] in who else 'ge'}] (n{p[:-1]}e) -- node[pos=.5,anchor=south {'west' if p[-1] == '1' else 'east'},inner sep=.7pt,font=\\bfseries\\footnotesize]{{{p[-1]}}} (n{p}e);\n")
    return pic("".join(b))


GOOD, BAD = dict(A="0", B="10", C="11"), dict(A="0", B="01", C="10")
OUT["16_pre_good"], OUT["16_pre_bad"] = trie(GOOD), trie(BAD, bad="A")


def cut(bits, parts, code, y=0.0, u=.5, style="good", h=.42):
    b, x = [], 0.0
    for q in parts:
        w = len(code[q]) * u
        b.append(f"\\node[{STY[style]},rounded corners=.5mm,minimum width={w * 10 - .7:.1f}mm,minimum height=4.6mm,inner sep=0pt,font=\\bfseries\\footnotesize] at ({x + w / 2:.3f},{y:.3f}){{{q}}};\n")
        x += w
    return "".join(b)


def bit_line(bits, y=0.0, u=.5):
    return "".join(f"\\node[font=\\footnotesize,text=c-read,inner sep=0pt] at ({(i + .5) * u:.3f},{y:.3f}){{{c}}};\n" for i, c in enumerate(bits))


OUT["16_read_good"] = pic(bit_line("0110") + cut("0110", "ACA", GOOD, -.48))
OUT["16_read_bad"] = pic(cut("010", "AC", BAD, .48, style="bad") + bit_line("010") + cut("010", "BA", BAD, -.48, style="bad"))

# exercise: which one is a prefix code?
OUT["16_x_good"] = trie(dict(p="0", q="10", r="110", s="111"), dx=.95, dy=.8)
OUT["16_x_bad"] = trie(dict(p="0", q="01", r="11"), dx=.95, dy=.8, bad="p")


# ---------------------------------------------------------------------- reading a coded text, bit by bit
def decode_steps(freq, bits, cols=3, u=.4):
    r = al.huffman(freq)
    code = r["code"]
    items = []
    d = al.decode(r["root"], bits)
    for st in d["steps"]:
        i = st["i"]
        # the bit row: used = gray, now = orange, letters under their bits
        b, x = [], 0
        for k, c in enumerate(bits):
            sty = "now" if k == i else ("plain" if k < i else "white")
            b.append(f"\\node[{STY[sty]},minimum width={u * 10 - .3:.1f}mm,minimum height=4.4mm,inner sep=0pt,font=\\footnotesize{chr(92) + 'bfseries' if k == i else ''}] at ({(k + .5) * u:.3f},0){{{c}}};\n")
        for q in st["out"]:
            w = len(code[q]) * u
            b.append(f"\\node[{STY['good']},rounded corners=.5mm,minimum width={w * 10 - .5:.1f}mm,minimum height=4.2mm,inner sep=0pt,font=\\bfseries\\footnotesize] at ({x + w / 2:.3f},-.47){{{q}}};\n")
            x += w
        b.append(f"\\path (0,.25) rectangle ({len(bits) * u:.2f},-.7);\n")
        body = pic("".join(b)) + "\\par\\vspace{1.2mm}" + pic(tree(r["root"], "r", dx=.98, dy=.78, bits=True, numbers=False, path=st["path"], ring=st["path"]))
        side = "left" if st["bit"] == "0" else "right"
        body += f"\\capt{{{side} to a leaf: \\good{{{st['letter']}}}. Back to the root.}}" if st["letter"] else f"\\capt{{Go {side}. No letter yet.}}"
        body = body.replace("\\capt{left to", "\\capt{Left to").replace("\\capt{right to", "\\capt{Right to")
        items.append((f"Bit {i + 1}: {st['bit']}", body))
    return steps(cols, items)


OUT["16_1_decode"] = decode_steps(da.HUF_1, da.HUF_1_BITS)


# ---------------------------------------------------------------------- why the rare letters go down
def leafy(w, name):
    return dict(w=w, name=name, kids=None)


def joined(a, b):
    return dict(w=a["w"] + b["w"], name=a["name"] + b["name"], kids=(a, b))


def swap_pic(hi, lo):
    """hi stands high, lo stands deep."""
    t = joined(hi, joined(leafy(10, "m"), joined(leafy(8, "n"), lo)))
    return pic(tree(t, "r", dx=1.0, dy=.8, bits=False))


X, Y = leafy(5, "x"), leafy(40, "y")
OUT["16_swap_bad"], OUT["16_swap_good"] = swap_pic(X, Y), swap_pic(Y, X)
assert 5 * 1 + 40 * 3 == 125 and 40 * 1 + 5 * 3 == 55


# ---------------------------------------------------------------------- counting the letters of a text
def tally(text):
    b = []
    for i, c in enumerate(text):
        b.append(f"\\node[{STY['plain']},minimum size=5.4mm,inner sep=0pt,font=\\bfseries\\footnotesize] at ({i * .6:.2f},0){{{c}}};\n")
    return pic("".join(b))


OUT["16_4_text"] = tally(da.HUF_4)
